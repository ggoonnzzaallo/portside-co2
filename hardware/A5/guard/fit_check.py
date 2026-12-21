"""Conservative clearance budgets for a loose gauge, not a latch or drop test."""
import numpy as np
from guard import part
# PCB ±0.20 total outline, ±0.10 thickness, each inside surface ±0.15.
p=.15
for axis,nom in [('width',12.8),('length',32.4)]:
    room=(nom+2*.40-2*p)-(nom+.20)
    print(axis,'total clearance at worst size',round(room,3))
    assert room>.25
pocket=.80+.55
print('rail/rib opening',pocket,'worst vertical clearance',pocket-.90-2*p)
assert pocket-.90-2*p>.14
# Conservative relative translation budget to component datum. Keep print
# uncertainty on both the locating face and the obstacle. The dry fixture
# assumes the base and cap are registered at the seam and no gross tilt.
a=np.deg2rad(1)
half=5.20*(np.sin(a)+np.cos(a))+.10
hx=half+.40+.20+p+p
hy=half+.40+.10+p+p
xmin,xmax=26.35-hx,26.35+hx
zmax=6.5+.50+.15+.55+p+p
x,y=np.meshgrid(np.linspace(xmin,xmax,160),np.linspace(-hy,hy,160))
gap=min(float(part(x,y,z,False).min()) for z in np.linspace(0,zmax,115))
print('Inflated U3',xmin,xmax,hy,zmax,'minimum sampled clearance',gap)
print('baffle/divider, posts, end wall, roof',xmin-19.82,6.28-hy,32.80-xmax,8.35-zmax)
assert gap>.07 and min(xmin-19.82,6.28-hy,32.80-xmax,8.35-zmax)>.07
