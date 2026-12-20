"""Two-part dimensional prototype. Units mm. Python 3 + numpy, vtk, trimesh.
Origin is the PCB top, centered on the USB-side edge. Positive Y toward D2.
Run directly. The output STLs are in their printing orientations.
"""
from pathlib import Path
import numpy as np
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D, vtkDecimatePro
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy
import trimesh
import sys
out=Path(__file__).parent
def box(x,y,z,a,b,c,w,h,d,r=0):
    u=abs(x-a)-.5*w+r
    v=abs(y-b)-.5*h+r
    t=abs(z-c)-.5*d+r
    p=np.maximum(np.maximum(u,v),t)
    return np.minimum(p,0)+np.sqrt(np.maximum(u,0)**2+np.maximum(v,0)**2+np.maximum(t,0)**2)-r
def shell(x,y,z,zmin,zmax,rim,r,roundz):
    u=abs(x-16.20)-16.20-rim+r
    v=abs(y)-6.4-rim+r
    p=np.minimum(np.maximum(u,v),0)+np.hypot(np.maximum(u,0),np.maximum(v,0))-r+roundz
    t=np.maximum(z-zmax,zmin-z)+roundz
    return np.minimum(np.maximum(p,t),0)+np.hypot(np.maximum(p,0),np.maximum(t,0))-roundz
def part(x,y,z,base):
    if base:
        # 1 mm plate. Edge rails register the board 0.45 mm above the inside face.
        floor=shell(x,y,z,-2.25,-1.25,1.10,2.10,.26)
        rim=shell(x,y,z,-1.44,-.80,.02,1.02,.045)
        window=shell(x,y,z,-2,0,-.52,.48,0)
        return np.minimum(floor,np.maximum.reduce([rim,-window,-box(x,y,z,0,0,-1,3.5,11.8,2)]))
    outer=shell(x,y,z,-1.25,8.85,1.10,2.10,.42)
    # Keep a straight lower seam and soften the roof.
    outer=np.where(z<0,shell(x,y,z,-1.25,8.85,1.10,2.10,.16),outer)
    void=shell(x,y,z,-4,7.75,.22,1.22,.36)
    wall=np.maximum(outer,-void)
    # Locating ribs touch bare FR4 only when the stack is pushed up 0.18 mm.
    for u,v,w,h in [(.78,6.16,1.28,.96),(.78,-6.16,1.28,.96),
                        (25.20,6.45,.92,.96),(25.20,-6.45,.92,.96)]:
        wall=np.minimum(wall,box(x,y,z,u,v,4.09,w,h,7.82,.16))
    wall=np.maximum(wall,-box(x,y,z,0,0,-.75,4.6,11.94,5.8,.32))
    # Three banks of vents. Keep the sensor shaded.
    for x0 in [21.85,24.10,26.35,28.60,30.85]:
        wall=np.maximum(wall,.65-np.hypot(x-x0,np.maximum(0,abs(z-4.26)-2.04)))
    for y0 in [-4.50,-2.25,0,2.25,4.50]:
        wall=np.maximum(wall,np.minimum(x-32.02,.65-np.hypot(y-y0,np.maximum(0,abs(z-4.26)-2.04))))
    # Isolate the light from the sensor. Apply translucent tape over the outer slot.
    d=np.hypot(x-17.77,np.maximum(0,abs(y-2.58)-2.09))
    wall=np.minimum(wall,np.maximum(np.maximum(d-2.20,1.38-d),max(1.40-z,z-7.95)))
    wall=np.maximum(wall,np.minimum(z-7.45,1.15-d))
    # Upper divider. Leave a slot over the passives, no hard contact with PCB.
    # The side walls retain the PCB at the bare margins between vents.
    if '--open' not in sys.argv:
        bottom=np.where(abs(y)<4.65,1.50,.52)
        wall=np.minimum(wall,np.maximum(np.maximum(abs(x-20.08)-.34,abs(y)-6.86),
                                        np.maximum(bottom-z,z-8.00)))
    return wall
def make(base,pitch=.135):
    ox,oy,oz=-2.117,-8.031,(-2.831 if base else -2.197)
    zs=np.arange(oz,0 if base else 9.6,pitch,dtype=np.float32)
    yy,xx=np.mgrid[:int(16.5/pitch),:int(36.8/pitch)].astype(np.float32)
    xx=xx*pitch+ox
    yy=yy*pitch+oy
    print('Sampling',base,flush=True)
    q=np.array([part(xx,yy,z,base) for z in zs],dtype=np.float32)
    data=vtkImageData()
    data.SetDimensions(*q.shape[::-1])
    data.SetSpacing(pitch,pitch,pitch)
    data.SetOrigin(ox,oy,oz)
    data.GetPointData().SetScalars(numpy_to_vtk(q.ravel(),deep=True))
    flight=vtkFlyingEdges3D();flight.SetInputData(data);flight.SetValue(0,0);flight.Update()
    print("Mesh",flight.GetOutput().GetNumberOfCells(),flush=True)
    cut=vtkDecimatePro();cut.SetInputConnection(flight.GetOutputPort());cut.SetTargetReduction(.96);cut.PreserveTopologyOn();cut.SplittingOff();cut.SetMaximumError(0.000035);cut.Update()
    print("Reduced",cut.GetOutput().GetNumberOfCells(),flush=True)
    for surface in [cut.GetOutput(),flight.GetOutput()]:
        points=vtk_to_numpy(surface.GetPoints().GetData()).astype(float)
        faces=vtk_to_numpy(surface.GetPolys().GetData()).reshape(-1,4)[:,1:]
        m=trimesh.Trimesh(vertices=points,faces=faces)
        if m.is_watertight and m.body_count==1 and m.is_winding_consistent:break
    if m.volume<0:m.invert()
    assert m.is_volume and m.body_count==1
    print('Base' if base else 'Cap',len(m.faces),'faces',m.extents.round(3),'volume mm3',round(m.volume,2),'closed solids',m.body_count,flush=True)
    if not base:m.apply_transform(np.diag([1.,-1.,-1.,1.]))
    m.apply_translation(-m.bounds[0])
    m.export(out/('Base.stl' if base else 'Cap.stl'))
    return m.volume
if __name__=='__main__':
    print('Total solid volume in cm3',(make(True)+make(False))/1000)
