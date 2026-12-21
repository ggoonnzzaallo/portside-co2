"""Run under KiCad 10 Python. Supply KiCad's actual F_Paste Gerber as argv[1]."""
import pcbnew as k
from pathlib import Path
import math,re,sys,csv
root=Path(__file__).resolve().parents[1]
b=k.LoadBoard(str(root/'Portside-A6.kicad_pcb'))
a=k.LoadBoard(str(root.parent/'A4/Portside-A4.kicad_pcb'))
def lands(board,ref):
    out=[]
    for p in board.FindFootprintByReference(ref).Pads():
        if not p.IsOnLayer(k.F_Cu):continue
        v=p.GetPosition(); d=p.GetSize()
        w,h=d.x,d.y
        if round(p.GetOrientationDegrees()/90)%2:w,h=h,w
        out.append((p.GetNumber(),v.x,v.y,w,h,p.GetNetname()))
    return sorted(out)
for ref in ('J1','U3'):
    x=lands(a,ref); y=lands(b,ref)
    assert len(x)==len(y)==(16 if ref=='J1' else 21)
    for old,new in zip(x,y):
        if ref=='U3' and old[0] in ('10','11'):
            assert old[-1]==new[-1] and old[0]==new[0]
            target={'10':(142025000,92500000,1550000,850000),'11':(143850000,94325000,850000,1550000)}
            assert all(abs(t-z)<3 for t,z in zip(target[old[0]],new[1:5])),new
        else:assert old==new,(old,new)
    print(ref,'A4 land comparison passed.')
r={d['Designator']:d for d in csv.DictReader(open(root/'CPL.csv'))}
assert len(r)==23 and r['J1']['Mid X']=='115.5500mm' and r['J1']['Mid Y']=='-90.0000mm'
assert r['U3']['Rotation']=='270' and r['J1']['Rotation']=='0'
for ref in ('R3','C4'):
    gap=min(math.hypot(max(0,abs(x-X)-(w+W)/2),max(0,abs(y-Y)-(h+H)/2))/1e6
        for _,x,y,w,h,_ in lands(b,ref) for _,X,Y,W,H,_ in lands(b,'U3'))
    print(ref,'to U3 copper, conservative mm',round(gap,5))
    assert gap>=1.-2e-6
for net in ('D+','D-'):
    tracks=[t for t in b.GetTracks() if t.GetNetname()==net]
    assert all(t.GetLayer()==k.F_Cu and not isinstance(t,k.PCB_VIA) for t in tracks)
    length=sum(t.GetLength() for t in tracks)/1e6
    print(net,'F.Cu mm',round(length,4));assert abs(length-7.136)<.002
g=Path(sys.argv[1]).read_text()
assert '%FSLAX46Y46*%' in g and '%MOMM*%' in g and '%LPC' not in g
assert set(re.findall(r'%TO\.C,(\w+)\*%',g))==set(r)
ap={int(i):(float(w),float(h)) for i,w,h in re.findall(r'%ADD(\d+)R,([.\d]+)X([.\d]+)\*%',g)}
active=False; flashes=[]
for line in g.splitlines():
    if line.startswith('%TO.C,'):active=line=='%TO.C,U3*%'
    if line=='%TD*%':active=False
    sel=re.fullmatch(r'D(\d+)\*',line)
    if sel:d=int(sel[1])
    if active and line.startswith(('X','Y')):
        m=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line);assert m,line
        flashes.append((int(m[1])/1e6-146.35,int(m[2])/1e6+90,*ap[d]))
ideal=[(x,y,1.8,1.8) for x in (-1.2,1.2) for y in (-1.2,1.2)]
for t in (-2.5,-1.25,0,1.25,2.5):
    for c in (-4.1,4.1):
        y=-4.24 if c<0 and t==-2.5 else c
        # The two moved centers are (-4.24,-2.5) and (-2.5,-4.24).
        ideal.extend([(t,y,.55,1.25),(y,t,1.25,.55)])
assert len(flashes)==len(ideal)==24
for expected in ideal:assert min(math.dist(v,expected) for v in flashes)<.000003
gaps=[min(math.hypot(max(0,abs(x-i)-w/2),max(0,abs(y-j)-h/2))-.30
          for x,y,w,h in flashes) for i in (-2.94,2.94) for j in (-2.94,2.94)]
print('Gerber U3 apertures',len(flashes),'minimum relief clearance mm',round(min(gaps),5))
assert min(gaps)>.25
if len(sys.argv)>=3:
    pos=list(csv.DictReader(open(sys.argv[2])))
    bom=list(csv.DictReader(open(root/'BOM.csv')))
    keys=[ref for row in bom for ref in row['Designator'].split(',')]
    assert len(pos)==len(keys)==23 and len({row['LCSC Part #'] for row in bom})==16
    assert sorted(keys)==sorted(r)==sorted(p['Ref'] for p in pos)
    for p in pos:
        name=p['Ref'];target=r[name]
        spec=next(row for row in bom if name in row['Designator'].split(','))
        fp=b.FindFootprintByReference(name)
        assert fp.GetField('LCSC').GetText()==spec['LCSC Part #']
        assert spec['Comment']==p['Val'] and spec['Footprint']==p['Package']
        assert p['Side']=='top' and target['Layer']=='Top'
        for axis in ('X','Y'):
            assert abs(float(target['Mid '+axis][:-2])-float(p['Pos'+axis]))<.000051
        assert (float(p['Rot'])-float(target['Rotation']))%360==0
    print('CAD, BOM, CPL and paste cross-check passed, 23 placements / 16 part IDs')

# Reconcile actual job metadata, mask and copper apertures after plotting.
import json
folder=Path(sys.argv[1]).parent
job=json.loads(next(folder.glob('*.gbrjob')).read_text())
assert job['GeneralSpecs']['ProjectId']['Revision']=='A6'
assert job['GeneralSpecs']['Finish']=='ENIG' and job['GeneralSpecs']['BoardThickness']==.8
assert [v['Thickness'] for v in job['MaterialStackup'] if 'Thickness' in v]==[.01,.035,.0994,.0152,.4808,.0152,.0994,.035,.01]
def shapes(ext):
    text=next(folder.glob('*.'+ext)).read_text()
    assert '%FSLAX46Y46*%' in text and '%MOMM*%' in text
    tools={}
    for code,params in re.findall(r'%ADD(\d+)RoundRect,([.\dX-]+)\*%',text):
        p=list(map(float,params.split('X')))
        assert p[-1]==0
        tools[int(code)]=(max(abs(x) for x in p[1:9:2]),max(abs(y) for y in p[2:9:2]),p[0])
    hits={}
    for line in text.splitlines():
        sel=re.fullmatch(r'D(\d+)\*',line)
        if sel:d=int(sel[1])
        pt=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line)
        if pt and d in tools:hits[(int(pt[1]),int(pt[2]))]=tools[d]
    return hits
places=[(142025000,-92500000),(143850000,-94325000)]
for ext in ('gtl','gts'):
    hits=shapes(ext)
    for x,y in places:
        a1,b1,radius=hits[x,y]
        assert sorted([a1,b1])==[.2125,.5625] and radius==.2125
        def margin(dx,dy):
            return math.hypot(max(0,abs(x/1e6-143.41-dx)-a1),
                              max(0,abs(y/1e6+92.94-dy)-b1))-radius-.30
        nominal=margin(0,0)
        shifted=min(margin(i,j) for i in (-.10,.10) for j in (-.10,.10))
        print(ext,(x,y),'relief nominal and ±0.10 XY corners mm',round(nominal,5),round(shifted,5))
        assert nominal>.34 and shifted>.21
# The actual relief site is the lower left in Gerber coordinates.
print('U3 relief paste gap, actual site, mm',round(gaps[0],5))
assert gaps[0]>.39
mask=next(folder.glob('*.gbs')).read_text()
for ref,net,y in [('TP10','VSENS',89150000),('TP11','GND',87100000)]:
    fp=b.FindFootprintByReference(ref)
    assert next(iter(fp.Pads())).GetNetname()==net
    assert ('%TO.C,'+ref+'*%\nX150800000Y-'+str(y)+'D03*') in mask
print('Stack, metadata and B.Mask probe access passed.')


# Verify exported legends rather than the PCB text settings alone.
for ext in ('gto','gbo'):
    silk=next(folder.glob('*.'+ext)).read_text()
    widths=re.findall(r'%ADD\d+C,([\d.]+)\*%',silk)
    assert widths and min(map(float,widths))>=.15
    print(ext,'minimum circular stroke mm',min(map(float,widths)))
sys.path.insert(0,str(root/'manufacturing'))
from panel import TABS
from relief import allowance
assert min(allowance())>.08
# Conservative pad, via and track rectangles against the web at the cut line.
# The filled layers and moving cutter need review in the production CAM.
bounds=[]
for fp in b.GetFootprints():
    for _,x,y,w,h,net in lands(b,fp.GetReference()):
        bounds.append((x/1e6-120,y/1e6-90,w/2e6,h/2e6,fp.GetReference()))
    for pad in fp.Pads():
        if pad.IsOnLayer(k.B_Cu):
            xy=pad.GetPosition()
            bounds.append((xy.x/1e6-120,xy.y/1e6-90,.50,.50,fp.GetReference()))
for track in b.GetTracks():
    a=track.GetStart();z=track.GetEnd();w=track.GetWidth()/2e6
    bounds.append(((a.x+z.x)/2e6-120,(a.y+z.y)/2e6-90,
                   w+abs(a.x-z.x)/2e6,w+abs(a.y-z.y)/2e6,track.GetNetname()))
for center,width in TABS:
    for side in (-1,1):
        distance,ref=min((math.hypot(max(0,abs(center-x)-width/2-u),
                              max(0,abs(6.4*side-y)-v)),ref) for x,y,u,v,ref in bounds)
        print('Tab X',center,'side',side,'screen mm',round(distance,4),ref)
        assert distance>=.5
