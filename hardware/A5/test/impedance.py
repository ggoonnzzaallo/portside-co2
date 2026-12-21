"""Odd-mode quasi-static 2-D differential microstrip screen. Dimensions in µm.
Half of the symmetric pair with a grounded symmetry plane. Solve dielectric
and vacuum cases to recover impedance from energy per unit length.
This omits pads, etch taper, coplanar metal, ESD and package discontinuities.
"""
from pathlib import Path
import csv
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
EPS0=8.8541878128e-12
C0=299792458.
def axis(segments):
    return np.concatenate([[0.],*[np.linspace(a,b,int(np.ceil((b-a)/step))+1)[1:]
                             for a,b,step in segments]])
def solve(gap,pitch,height=99.4,er=4.1,width=180.,metal=35.,mask=10.):
    l=gap/2; r=l+width
    x=axis([(0,l-90,pitch*3),(l-90,l-mask,pitch),(l-mask,l,pitch),(l,r,pitch),
            (r,r+mask,pitch),(r+mask,r+100,pitch),(r+100,r+500,pitch*4),(r+500,r+2200,pitch*16)])
    y=axis([(0,height,pitch),(height,height+mask,pitch),(height+mask,height+metal,pitch),
            (height+metal,height+metal+mask,pitch),(height+metal+mask,height+200,pitch),
            (height+200,height+500,pitch*4),(height+500,height+2300,pitch*16)])
    X,Y=np.meshgrid(x,y)
    driven=(X>=l)&(X<=r)&(Y>=height)&(Y<=height+metal)
    free=~driven&(X>0)&(Y>0)&(X<x[-1])&(Y<y[-1])
    midx,midy=(X[:-1,:-1]+X[1:,1:])/2,(Y[:-1,:-1]+Y[1:,1:])/2
    coat=(midy<height+mask)|((midx>=l-mask)&(midx<=r+mask)&(midy<height+metal+mask))
    eps=np.where(midy<height,er,np.where(coat,3.5,1.))
    n=X.size;nodes=np.arange(n).reshape(X.shape)
    a,b,c,d=nodes[:-1,:-1],nodes[:-1,1:],nodes[1:,:-1],nodes[1:,1:]
    i=np.stack([a,c,a,b]).ravel();j=np.stack([b,d,c,d]).ravel()
    aspect=np.diff(y)[:,None]/np.diff(x)[None,:]
    def capacitance(e):
        gx=e*aspect/2;gy=e/aspect/2
        g=np.stack([gx,gx,gy,gy]).ravel()
        mat=coo_matrix((np.r_[g,g,-g,-g],(np.r_[i,j,i,j],np.r_[i,j,j,i])),shape=(n,n)).tocsr()
        v=driven.ravel().astype(float);idx=free.ravel()
        v[idx]=spsolve(mat[idx][:,idx],-(mat@v)[idx])
        return EPS0*np.sum(g*(v[i]-v[j])**2)
    full,air=capacitance(eps),capacitance(1.)
    return 2/(C0*np.sqrt(full*air)),full/air
if __name__=='__main__':
    rows=[]
    for gap in (320,470,1720):
        results=[]
        for step in (5.,2.5):
            z,k=solve(gap,step)
            rows.append([gap,step,round(z,3),round(k,4)])
            results.append(z)
        assert abs(results[-1]-results[0])<1.5
        print(gap,results)
    with open(Path(__file__).with_suffix('.csv'),'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['edge_gap_um','fine_pitch_um','differential_ohms','effective_permittivity'])
        w.writerows(rows)
