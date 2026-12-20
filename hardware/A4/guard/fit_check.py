"""Worst-case rectangular SCD40 envelope, in mm. This is a screening budget."""
import numpy as np
from guard import part
# Use 10.4 mm even though the molded cap is narrower. Relative yaw allowance
# includes both placement and PCB rotation. FDM and XY placement are assumptions.
a=np.deg2rad(1.)
half=5.20*(np.sin(a)+np.cos(a))+.22+.10+.15
xmin,xmax=26.35-half,26.35+half
zmax=6.5+.50+.15+.18+.15 # package, solder, upward play and print allowance
xs=np.linspace(xmin,xmax,145)
ys=np.linspace(-half,half,145)
x,y=np.meshgrid(xs,ys)
# Test a solid envelope at 0.08 mm resolution, not just the four corners.
gap=min(float(part(x,y,z,False).min()) for z in np.linspace(0,zmax,96))
print('U3 inflated extents',xmin,xmax,half,zmax,'minimum sampled clearance',gap)
print('divider, posts, end wall and roof',xmin-20.42,5.97-half,32.62-xmax,7.75-zmax)
assert gap>0.05 and min(xmin-20.42,5.97-half,32.62-xmax,7.75-zmax)>.05
