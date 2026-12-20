"""Portside A0 bare-board thermal screening model. Dimensions in mm unless noted."""
from pathlib import Path
import shutil, subprocess, tempfile, os, re, sys, csv, io
import numpy as np
from PIL import Image
from scipy import sparse as sp
from scipy.sparse.linalg import splu

HERE = Path(__file__).resolve().parent
PCB = HERE.parent / 'Portside-A0.kicad_pcb'
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')
ROOM = 22.
def plots(tmp):
    cli = os.getenv('KICAD_CLI','kicad-cli')
    subprocess.run([cli,'pcb','export','svg','--mode-multi','--layers',','.join(LAYERS),
        '--page-size-mode','2','--exclude-drawing-sheet','--drill-shape-opt','0',
        '-o',str(tmp)+os.sep,str(PCB)],check=True)
    return [next(tmp.glob('*'+s.replace('.','_')+'.svg')) for s in LAYERS]

def mesh(files, step=.20):
    # Image alpha is a coverage integrator for KiCad's exact four vector plots.
    nx,ny=round(31.56/step),round(14/step)
    dx,dy=31.56/nx,14/ny
    y,x=np.mgrid[:ny,:nx]
    x=(x+.5)*dx-.96
    y=(y+.5)*dy-7
    def layer(file):
        k=6
        raw=subprocess.check_output(['rsvg-convert','-w',str(nx*k),'-h',str(ny*k),str(file)])
        alpha=np.asarray(Image.open(io.BytesIO(raw)).getchannel('A'),float)/255
        return alpha.reshape(ny,k,nx,k).mean(axis=(1,3))
    cu=np.stack([layer(file) for file in files])
    # In1 has one circular flash per through via. Use known 0.25 mm drills.
    vias=re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="0.2700"',files[1].read_text())
    assert len(vias)==33, 'Check export and A0 revision before running'
    barrel=np.zeros_like(x)
    for xx,yy in vias:
        r=np.hypot(x+.96-float(xx),y+7-float(yy))
        weights=np.maximum(0,1-r/max(.19,1.3*step))
        barrel+=weights/weights.sum()
    # Rounded board ends and USB tongue. Approximate small shoulder fillets.
    extent=np.hypot(np.maximum(np.abs(x-15.3)-14.3,0),np.maximum(abs(y)-6,0))<=1
    extent|=(x<0)&(abs(y)<3.05)
    return dx,dy,x,y,cu,barrel,extent

def network(grid, control='slot', inner=18, contact=.025, h=11., package=.055, warm=.05):
    dx,dy,x,y,cu,barrel,mask=grid
    cu=cu.copy()
    cut=np.hypot(x-16.75,np.maximum(abs(y)-5,0)) < .6
    if control=='slot':
        mask=mask & ~cut
    elif control=='plane':
        # Counterfactual continuous GND, maintaining U3 signal and supply routing.
        cu[1,(x>15.80)&(x<17.75)&(abs(y)<6.6)]=1
    else:
        assert control=='fr4'
    # A cell in each of four sheets has an FR4 share plus drawn copper.
    # Drilled holes approximated as solid annular pads with a barrel link.
    t=np.array([35,inner,inner,35])*1e-6
    fr=(.0008-t.sum())/3
    slab=fr*np.array([.5,1,1,.5])[:,None,None]
    cu=cu*t[:,None,None]
    gxy=.30*slab+390*cu
    area=dx*dy*1e-6
    capacity=(1.65e6*slab+3.45e6*cu)*area
    N=mask.sum()
    idx=np.zeros_like(gxy,dtype=int)-1
    idx[:,mask]=np.arange(4*N).reshape(4,-1)
    # Three extra package nodes for bridge, regulator and sensor.
    n=4*N+3
    c=np.r_[capacity[:,mask].ravel(),.055,.015,.60]
    air=np.zeros(n)
    plug=np.zeros(n)
    edges=[]
    def connect(i,j,g):
        edges.append((np.ravel(i),np.ravel(j),np.ravel(g)))
    def sheets(i,j,a,b,aspect):
        ok=(i>=0)&(j>=0)
        connect(i[ok],j[ok],(2*a*b/(a+b)*aspect)[ok])
    sheets(idx[:,:,:-1],idx[:,:,1:],gxy[:,:,:-1],gxy[:,:,1:],dy/dx)
    sheets(idx[:,:-1,:],idx[:,1:,:],gxy[:,:-1,:],gxy[:,1:,:],dx/dy)
    for k in range(3):
        # 20 um assumed copper wall thickness, annular conductance in parallel.
        gz=.30*area/fr+barrel*390*np.pi*.00025*20e-6/(fr+(t[k]+t[k+1])*.5)
        connect(idx[k,mask],idx[k+1,mask],gz[mask])
    def distribute(weight,g):
        assert weight.sum()>0
        return weight*(g/weight.sum())
    # Host contact allocated to front and back J1 copper, shell tabs included.
    pin=mask & (x<1.5) & (abs(y)<3.85)
    for k in (0,3):
        plug[idx[k,pin]]=distribute(cu[k,pin],.5*contact)
        air[idx[k,mask]]=h*area
    # Package contact to lead/pad regions; remove shadowed top area for air loss.
    for p,(cx,cy,w,b,k,exposed) in enumerate([
            (10,-.975,4.4,5,.025,45),(10,4.5,1.7,2.9,.015,14),
            (24,0,10.1,10.1,package,365)]):
        rx,ry=abs(x-cx),abs(y-cy)
        under=mask & (rx<w/2) & (ry<b/2)
        air[idx[0,under]]=0
        air[4*N+p]=h*exposed*1e-6
        if p<2:
            pads=mask&(abs(rx-[2.8625,1.1375][p])<[.72,.46][p])&(ry<[2.21,1.25][p])
        else:
            pads=mask&(((rx<2.4)&(ry<2.4))|((rx<2.95)&(abs(ry-4.15)<.84))|
                       ((ry<2.95)&(abs(rx-4.15)<.84)))
        wgt=cu[0,pads]
        connect(idx[0,pads],np.full(wgt.size,4*N+p),distribute(wgt,k))
    i,j,g=(np.concatenate(values) for values in zip(*edges))
    A=sp.coo_matrix((-np.r_[g,g],(np.r_[i,j],np.r_[j,i])),shape=(n,n)).tocsc()
    A+=sp.diags(air+plug-np.asarray(A.sum(axis=1)).ravel())
    assert np.max(np.abs(A@np.ones(n)-air-plug)) < 1e-12
    return A,c,air,plug,plug+warm*air,mask

def power(n, slow=False):
    q=np.zeros(n)
    amps=.0032 if slow else .015
    q[-3:]=[.033,1.7*(.010+amps),3.3*amps]
    return q

def equilibria(net):
    A,c,air,plug,host,mask=net
    n=A.shape[0]
    rhs=np.stack([host,power(n),power(n,True)],axis=1)
    terms=splu(A,permc_spec='MMD_AT_PLUS_A').solve(rhs)
    assert abs((air+plug)@terms-rhs.sum(axis=0)).max()<1e-7
    return terms

def cycle(net,dt=15):
    # Begin at ambient, condition for 15 min. Step target for 20 min then return.
    A,c,air,plug,host,mask=net
    n=len(c)
    factor=splu((A+sp.diags(c/dt)).tocsc(),permc_spec='MMD_AT_PLUS_A')
    q=np.stack([power(n),power(n,True)],axis=1)
    temp=np.zeros_like(q)
    traces=[]
    shell=4.
    for sec in range(0,3001,dt):
        if sec:
            target=18. if 900<sec<=2100 else 4.
            shell=target+(shell-target)*np.exp(-dt/150.)
            rhs=q+host[:,None]*shell+c[:,None]*temp/dt
            temp=factor.solve(rhs)
        traces.append([sec,ROOM+shell,ROOM+temp[-1,0],ROOM+temp[-1,1]])
    return np.asarray(traces)

def scenario(files):
    grid=mesh(files)
    cases=[('routed',{}),('slot filled with FR4',dict(control='fr4')),
           ('solid ground across neck',dict(control='plane')),
           ('35 um inner copper',dict(inner=35)),
           ('weak contact',dict(contact=.008)),('strong contact',dict(contact=.080)),
           ('stagnant',dict(h=7)),('more cooling',dict(h=17)),
           ('low package coupling',dict(package=.02)),('high package coupling',dict(package=.12)),
           ('no local air warming',dict(warm=0)),('higher air warming',dict(warm=.15)),
           ('finer grid',dict(step=.125)),('coarser grid',dict(step=.25))]
    rows=[]
    for name,p in cases:
        net=network(mesh(files,p['step'])) if 'step' in p else network(grid,**p)
        terms=equilibria(net)
        gain,p5,p30=terms[-1]
        row=[name,ROOM+4*gain+p5,ROOM+18*gain+p5,ROOM+4*gain+p30,ROOM+18*gain+p30,
             14*gain,50/(14*gain),p5,p30]
        print(name,*(round(float(t),3) for t in row[1:]),flush=True)
        rows.append(row)
        if name=='routed':
            mask=net[-1]
            maps=[]
            for rise in (4,18):
                z=np.full(mask.shape,np.nan)
                z[mask]=(terms[:,0]*rise+terms[:,1])[:mask.sum()]+ROOM
                maps.append(z)
            ref=net
    trace=cycle(ref)
    fine=cycle(ref,5)
    err=np.max(abs(trace-fine[::3]))
    print('Max dt error',err,'K',flush=True)
    np.savetxt(HERE/'cycle.csv',trace,delimiter=',',fmt='%.4f',header='seconds,shell_C,package_5s_C,package_30s_C',comments='')
    with open(HERE/'sensitivity.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['case','idle_5s_C','load_5s_C','idle_30s_C','load_30s_C','host_swing_K','max_slope_for_50ppm_per_K','self_5s_K','self_30s_K'])
        for row in rows: w.writerow([row[0]]+[round(v,4) for v in row[1:]])
    return maps,trace,rows

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        maps,trace,rows=scenario(plots(Path(folder)))
        if '--plot' in sys.argv:
            from graphics import plot_heat
            plot_heat(maps,trace,rows)
