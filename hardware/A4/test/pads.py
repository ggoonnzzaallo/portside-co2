"""Screen both faces for through-drill overlap with pad openings using KiCad 10 pcbnew.
Applies to these boards with 1:1 mask and cardinal pad rotations.
Uses conservative bounding rectangles even for round test pads and rounded corners.
Usage: KiCad python3 pads.py [board.kicad_pcb]
"""
import math, sys
from pathlib import Path
import pcbnew as k
path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'Portside-A4.kicad_pcb'
b=k.LoadBoard(str(path))
pads=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if not pad.IsOnLayer(k.F_Mask) and not pad.IsOnLayer(k.B_Mask):continue
        size, pos = pad.GetSize(),pad.GetPosition()
        w,h=size.x/2e6,size.y/2e6
        assert pad.GetOrientationDegrees()%90==0
        if round(pad.GetOrientationDegrees()/90)%2: w,h=h,w
        pads.append((fp.GetReference(),pad.GetNumber(),pos.x/1e6,pos.y/1e6,w,h))
gaps=[]
for via in b.GetTracks():
    if not isinstance(via,k.PCB_VIA):continue
    pos=via.GetPosition()
    a,d=pos.x/1e6,pos.y/1e6
    gap,ref,num=min((math.hypot(max(0,abs(a-x)-w),max(0,abs(d-y)-h))-via.GetDrillValue()/2e6,r,p) for r,p,x,y,w,h in pads)
    gaps.append((round(gap,5),ref,num,via.GetNetname(),round(a,4),round(d,4)))
for g in sorted(gaps):
    if g[0]<.150:print('Review (mm, ref, pad, net, X, Y)',g)
print(path.name,'vias',len(gaps),'openings',len(pads),'minimum drill-to-opening margin (mm)',min(gaps)[0])
# 0.15 is a project screening target. Confirm tolerances with the assembler.
assert gaps and min(gaps)[0]>=.15
