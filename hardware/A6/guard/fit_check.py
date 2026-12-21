"""Centered, loose dry gauge only. Verify the alignment and roll limits physically."""
import numpy as np
from guard import part, SLOT, REAR, TOP, ROOF
p=.15  # each printed face
shift=.15  # measured max center error at either station, includes board yaw
for axis,nom in [('width',12.8),('length',32.4)]:
    room=(nom+2*.40-2*p)-(nom+.20)
    print(axis,'total clearance at worst size',round(room,3))
    assert room>.25
assert .80+.55-.90-2*p>.14
# At either station the edge is at least 6.15 mm from the cap center.
# At the front check the full planar portion past the PCB's rounded corner.
for station,x,edge in [('front',1.45,SLOT/2),('rear',19.60,REAR)]:
    overlap=12.60/2-shift-edge-p
    print(station,'minimum side overlap',round(overlap,3))
    assert overlap>.09
    for sign in (-1,1):
        assert float(part(np.array(x),np.array(sign*(edge+.08)),.66,False))<0
# Upper bound on pitch with opposite stops engaged. Assume supported
# FR4 at front and both rear ribs engaged. Inspect base seating before use.
low=-.8-p+.7
zstop=.55+p
slope=(zstop-low)/(19.60-1.45)
roll=np.deg2rad(.5)
pitch=np.arctan(slope)
height=7.15
angled=5.2*(np.sin(np.deg2rad(1))+np.cos(np.deg2rad(1)))+.10
hx=angled+shift+p+height*np.sin(pitch)+.02
hy=angled+shift+p+height*np.sin(roll)+.02
xmin,xmax=26.35-hx,26.35+hx
# Independently combine vertical and lateral extrema. Allow roll at full width.
zmax=zstop+(xmax-19.6)*slope+height+hy*np.sin(roll)+p
x,y=np.meshgrid(np.linspace(xmin,xmax,180),np.linspace(-hy,hy,160))
gap=min(float(part(x,y,z,False).min()) for z in np.linspace(0,zmax,121))
print('Pitch screen deg',round(np.rad2deg(pitch),3),'inflated U3 bounds',xmin,xmax,hy,zmax)
print('Sampled gap',round(gap,4),'roof',round(ROOF-zmax,4))
assert min(gap,ROOF-zmax)>.07
# Approximate shoulder at the plug and D2 nearest the relocated stop.
# The opening applies to the installed shoulder, not the cantilevered tip.
plug_side=SLOT/2-5.35-.1-shift-p
plug_top=3.15-1.75-zstop-.12-p
d2_gap=19.22-(17.77+.90+.10+shift+p)
print('J1 shoulder side and height, D2 longitudinal',plug_side,plug_top,d2_gap)
assert min(plug_side,plug_top,d2_gap)>.07
