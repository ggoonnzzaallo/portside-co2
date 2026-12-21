"""Bound the SCD40 relief against placement, stencil and mask error, in mm.
Dimensions are checked separately on the actual plots in test/factory.py.
"""
from math import sin,cos,radians,hypot
import argparse
def allowance(xy=.1,yaw=1.,mask=.075,stencil=.075,spread=.05):
    # For yaw up to 5 degrees one corner coordinate approaches each land
    # monotonically while the other approaches its center. Use both extrema.
    if not (0<=yaw<=5 and all(0<=i<=.5 for i in (xy,mask,stencil,spread))):
        raise ValueError("invalid tolerance or outside model range")
    values=[]
    for angle in (-yaw,yaw):
        a=radians(angle)
        u=2.94*(cos(a)-sin(a))
        v=2.94*(sin(a)+cos(a))
        for x,y in ((u,v),(v,u)):
            def gap(cx,w,h,r,e):
                return hypot(max(0,abs(cx-x)-w-xy-e),max(0,abs(2.5-y)-h-xy-e))-r-.30
            values.append((gap(4.325,.5625,.2125,.2125,0),
                           gap(4.325,.5625,.2125,.2125,mask),
                           gap(4.24,.625,.275,0,stencil)-spread))
    return tuple(map(min,zip(*values)))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name,value in [('xy',.10),('yaw',1.),('mask',.075),('stencil',.075),('spread',.05)]:
        ap.add_argument('--'+name,type=float,default=value)
    args=vars(ap.parse_args())
    print('X/Y and registration per axis, spread radial in mm, yaw in degrees',args)
    for name,v in [('Nominal',allowance(0,0,0,0,0)),('Tolerance case',allowance(**args))]:
        print(name, 'copper %.5f, mask %.5f, paste %.5f mm'%v)
    if min(allowance(**args))<=0:raise SystemExit("HOLD — keep-free intersection")
    print("Geometry only. Check actual overlay, wetting and flux on the line.")
