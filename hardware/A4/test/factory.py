"""Run under KiCad 10 Python. Supply KiCad's actual F_Paste Gerber as argv[1]."""
import pcbnew as k
from pathlib import Path
import math,re,sys,csv
root=Path(__file__).resolve().parents[1]
b=k.LoadBoard(str(root/'Portside-A4.kicad_pcb'))
a=k.LoadBoard(str(root.parent/'A3/Portside-A3.kicad_pcb'))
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
    assert x==y and len(y)==(16 if ref=='J1' else 21),ref
    print(ref,len(y),'copper lands unchanged from A3 including net and dimensions')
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
    for c in (-4.1,4.1):ideal.extend([(t,c,.55,1.25),(c,t,1.25,.55)])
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
