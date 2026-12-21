"""Full-population A6 cost study only. Run with KiCad 10 pcbnew. No automatic release."""
from pathlib import Path
import csv,re,sys,os,uuid,math,shutil,subprocess as sp,zipfile as z
import gc
gc.disable()
import pcbnew as k
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
d=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path.cwd()/'panel'
d.mkdir(parents=True,exist_ok=True)
cli=os.environ.get('KICAD_CLI','kicad-cli')
stem='Portside-A6'
job='Portside-A6-10up'
def xy(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
W,H=112.8,96.
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'portside-a6-10up-'+x))
parts=[]
def ref(r,n):
    a,i=re.fullmatch('([A-Z]+)([0-9]+)',r).groups()
    return a+str(n*100+int(i))
def fmt(p):return '%.6f %.6f'%p
def shape(typ,fields,layer='Edge.Cuts',fill=''):
    parts.append(f'\n\t(gr_{typ} {fields} (stroke (width {0 if fill else .05}) (type default)) {fill} (layer "{layer}") (uuid "{uid("rail"+str(len(parts)))}"))')
def line(a,b):
    if math.dist(a,b)>.00001:shape('line',f'(start {fmt(a)}) (end {fmt(b)})')
def arc(a,m,b):shape('arc',f'(start {fmt(a)}) (mid {fmt(m)}) (end {fmt(b)})')
def dot(x,y,r,layer):shape('circle',f'(center {x} {y}) (end {x+r} {y})',layer,'(fill yes)')
# Outer contour and round tooling holes.
for a,b in zip([(0,0),(W,0),(W,H),(0,H)],[(W,0),(W,H),(0,H),(0,0)]):line(a,b)
for i,(x,y) in enumerate([(5,5),(W-5,5),(5,H-5),(W-5,H-5)]):
    parts.append(f'\n\t(footprint "" (layer "F.Cu") (uuid "{uid("hole"+str(i))}") (at {x} {y}) (property "Reference" "H{i+1}" (at 0 0 0)(layer "F.Fab")(hide yes)) (attr exclude_from_pos_files exclude_from_bom board_only) (pad "" np_thru_hole circle (at 0 0)(size 2 2)(drill 2)(layers "*.Cu" "*.Mask")(uuid "{uid("drill"+str(i))}")))')
for x,y in [(16,5),(W-16,5),(16,H-5)]:
    dot(x,y,.5,'F.Cu');dot(x,y,1,'F.Mask')
# Slots. The webs are 1.60 and 2.00 mm minimum at the slot midlines.
# Use R1 cutter ends. Cut the webs flush at both edges under local support.
def pockets(x0,edge,stop,sign):
    def v(x,y):return (x0+sign*x,y)
    s=2**-.5
    line(v(1,10),v(stop-1,10))
    arc(v(0,11),v(1-s,11-s),v(1,10))
    line(v(0,11),v(0,85))
    arc(v(0,85),v(1-s,85+s),v(1,86))
    line(v(1,86),v(stop-1,86))
    for i in range(6):
        y=10+14.8*i
        arc(v(stop-1,y),v(stop,y+1),v(stop-1,y+2))
        if i==5: break
        line(v(stop-1,y+2),v(edge+1,y+2))
        arc(v(edge+1,y+2),v(edge+1-s,y+3-s),v(edge,y+3))
        line(v(edge,y+3),v(edge,y+13.8))
        arc(v(edge,y+13.8),v(edge+1-s,y+13.8+s),v(edge+1,y+14.8))
        line(v(edge+1,y+14.8),v(stop-1,y+14.8))
for side in (1,-1):
    def mirror(x):return x if side==1 else W-x
    pockets(mirror(6),13,13+3.1-.8,side)
    pockets(mirror(53.4),2,53.4-(19+19.7+1),-side)
    a,c=mirror(19+3.1+.8+1),mirror(19+19.7-1-1)
    for i in range(6):
        y=10+14.8*i
        line((a,y),(c,y));line((a,y+2),(c,y+2))
        arc((a,y),(a-side,y+1),(a,y+2));arc((c,y),(c+side,y+1),(c,y+2))
# Use native KiCad rotation for pad orientations, graphics, zones, vias and routes.
def readcsv(path):
    with path.open() as f:return list(csv.DictReader(f))
def savecsv(name,rows):
    with (d/name).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader();out.writerows(rows)
cpl=readcsv(src/'CPL.csv');bom=readcsv(src/'BOM.csv');places=[]
panel_sites=readcsv(src/'manufacturing/Overlay-only.csv')
sites=sorted({r['Site'] for r in panel_sites})
assert sites==[s+str(i) for s in 'LR' for i in range(1,6)]
for n,site in enumerate(sites,1):
    b=k.LoadBoard(str(src/(stem+'.kicad_pcb')))
    old=xy(120,90);new=xy(19 if n<=5 else W-19,18.4+14.8*((n-1)%5))
    for fp in b.GetFootprints():fp.SetReference(ref(fp.GetReference(),n))
    for v in list(b.GetDrawings()):
        if v.GetLayer()==k.Edge_Cuts:b.Delete(v)
    for v in list(b.GetFootprints())+list(b.GetTracks())+list(b.GetDrawings())+list(b.Zones()):
        if isinstance(v,k.ZONE):v.UnFill()
        if n>5:v.Rotate(old,k.EDA_ANGLE(180,k.DEGREES_T))
        v.Move(new-old)
    tmp=d/'scratch.kicad_pcb'
    k.SaveBoard(str(tmp),b)
    data=tmp.read_text()
    header=data[:data.index('\n\t(footprint ')]
    raw=data[len(header):data.rindex('\n\t(embedded_fonts')]
    raw=re.sub(r'\(uuid "([^"]+)"\)',lambda m:'(uuid "'+uid(site+m[1])+'")',raw)
    raw=re.sub(r'\(net "([^"]+)"\)',lambda m:'(net "' +site+'_'+m[1]+'")',raw)
    parts.append(raw)
    for r in cpl:
        key=r['Designator']
        point=next(p for p in panel_sites if p['Site']==site and p['Ref']==key)
        places.append(dict(r,Designator=ref(key,n),**{'Mid X':'%.4fmm'%float(point['X right from left mm']),'Mid Y':'%.4fmm'%-float(point['Y down from top mm']),'Rotation':point['CCW deg']}))
tmp.unlink()
for row in bom:
    row['Designator']=','.join(ref(r,n) for n in range(1,11) for r in row['Designator'].split(','))
savecsv('BOM.csv',bom);savecsv('CPL.csv',places)
pcb=d/(job+'.kicad_pcb')
pcb.write_text(header+''.join(parts)+'\n\t(embedded_fonts no)\n)\n')
shutil.copy(src/(stem+'.kicad_pro'),pcb.with_suffix('.kicad_pro'))
for key in ('Portside.pretty','fp-lib-table'):
    if not (d/key).exists():(d/key).symlink_to(src/key)
def run(*args):sp.run([cli,'pcb',*map(str,args),str(pcb)],check=True)
run('drc','--all-track-errors','--refill-zones','--save-board','-o',d/'drc.txt')
print((d/'drc.txt').read_text()[:1200])
assert all('** Found 0 '+t in (d/'drc.txt').read_text() for t in ('DRC violations','unconnected pads','Footprint errors'))
run('export','pos','--format','csv','--units','mm','-o',d/'pos.csv')
pos=readcsv(d/'pos.csv')
assert len(places)==len(pos)==230
expected={r['Designator']:r for r in places}
byref={f:r for r in bom for f in r['Designator'].split(',')}
assert len(byref)==230 and set(byref)==set(expected)=={p['Ref'] for p in pos}
for p in pos:
    r=expected[p['Ref']]
    assert p['Side']=='top' and byref[p['Ref']]['Comment']==p['Val'] and byref[p['Ref']]['Footprint']==p['Package']
    assert (float(p['Rot'])-float(r['Rotation']))%360==0
    assert all(abs(float(p['Pos'+q])-float(r['Mid '+q][:-2]))<.00005 for q in 'XY')
    if p['Ref'].startswith('J'): assert min(float(p['PosX']),W-float(p['PosX']))-6.8-6>1.7499
ptext=pcb.read_text()
assert ptext.count('(via\n')==380 and ptext.count('(zone\n')==20
assert all(ptext.count('(net "' + s+'_GND")')==85 for s in sites)
out=d/'fab';out.mkdir(exist_ok=True)
run('export','gerbers','-o',str(out)+'/', '-l','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts')
run('export','drill','-o',str(out)+'/')
def flashes(g):
    apert={int(i):(round(float(w),5),round(float(h),5)) for i,w,h in re.findall(r'%ADD(\d+)R,([.\d]+)X([.\d]+)\*%',g)}
    for i,params in re.findall(r'%ADD(\d+)RoundRect,([.\dX-]+)\*%',g):
        vs=[float(v) for v in params.split('X')]
        apert[int(i)]=(vs[0],max(map(abs,vs[1:9:2])),max(map(abs,vs[2:9:2])))
    hits={};who=None
    for s in g.splitlines():
        if s.startswith('%TO.C,'):who=s[6:-2]
        if s=='%TD*%':who=None
        if re.fullmatch(r'D\d+\*',s):tool=int(s[1:-1])
        if who and s.endswith('D03*'):
            m=re.fullmatch('X(-?\\d+)Y(-?\\d+)D03\\*',s)
            assert m
            hits.setdefault(who,[]).append((int(m[1]),int(m[2]),apert[tool]))
    return hits
paste=next(out.glob('*.gtp'))
with z.ZipFile(src/'manufacturing/A6-review-only.zip') as archive:
    base=flashes(archive.read(next(k for k in archive.namelist() if k.endswith('.gtp'))).decode())
hits=flashes(paste.read_text())
assert set(hits)==set(expected) and len(base['U3'])==24
for n in range(1,11):
    sign=1 if n<=5 else -1
    for label,ops in base.items():
        actual=hits[ref(label,n)]
        assert len(ops)==len(actual)
        for x,y,size in ops:
            xx=round((19 if sign==1 else W-19)*1e6)+sign*(x-120000000)
            yy=-(18400000+14800000*((n-1)%5))+sign*(y+90000000)
            assert any(abs(xx-X)<=3 and abs(yy-Y)<=3 and size==wh for X,Y,wh in actual),(n,label,x,y)
assert len(list(out.iterdir()))==12
drill=next(out.glob('*.drl')).read_text()
assert 'T1C0.250' in drill and 'T2C2.000' in drill and 'NonPlated,NPTH' in drill
assert drill.split('\nT1\n')[1].split('\nT2\n')[0].count('X')==380
assert drill.split('\nT2\n')[1].count('X')==4
assert sum(map(len,hits.values()))==1100
for filename,files in [('A6-10up-Quote.zip',sorted(out.iterdir())),('A6-10up-Paste.zip',[paste])]:
    with z.ZipFile(d/filename,'w',z.ZIP_DEFLATED) as pack:
        for f in files:pack.write(f,f.name)
print('Verified 230 placements / 380 vias / 20 GND zones / 240 U3 apertures / 10 plugs. Quoting only.')
