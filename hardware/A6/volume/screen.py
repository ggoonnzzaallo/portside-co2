"""Two what-if changes to the A6 board. Neither variant is released for fabrication."""
import os,subprocess as sp,sys,tempfile,re,shutil
from pathlib import Path
a6=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
stem='Portside-A6'
src=(a6/(stem+'.kicad_pcb')).read_text()
assert src.count('(drill 0.25)')==38 and src.count('(size 0.54)')==38
def two_layers(s):
    # Keep top fanout. Move power routes, bridge and both GND pours to B.Cu.
    s=re.sub(r'\n\t\t\([46] "In[12].Cu" signal\)','',s)
    a=s.index('(layer "dielectric 1"')
    b=s.index('(layer "B.Cu"',a)
    s=s[:a]+'''(layer "dielectric 1"
            (type "core") (thickness 0.71) (material "FR4")
            (epsilon_r 4.48) (loss_tangent 0.02)
        )
        '''+s[b:]
    return re.sub(r'"In[12]\.Cu"','"B.Cu"',s)
for name,s in [('baseline',src),('via030',src.replace('(drill 0.25)','(drill 0.3)')),('two_layer',two_layers(src))]:
    with tempfile.TemporaryDirectory() as directory:
        p=Path(directory)
        for f in ['.kicad_pro','.kicad_sch']:shutil.copy(a6/(stem+f),p/(stem+f))
        for f in ['Portside.pretty','Portside.kicad_sym','sym-lib-table','fp-lib-table']:
            (p/f).symlink_to(a6/f)
        brd=p/(stem+'.kicad_pcb')
        brd.write_text(s)
        drc=sp.run([os.environ.get('KICAD_CLI','kicad-cli'),'pcb','drc','--schematic-parity','--all-track-errors','--refill-zones','-o',str(p/'drc.rpt'),str(brd)],check=True,capture_output=True)
        r=(p/'drc.rpt').read_text()
        print(name, re.findall(r'^\*\* Found .*',r,re.M))
        if name=='two_layer': print('\n'.join(t for t in r.splitlines() if t.startswith('['))[:1300])
        else:
            pads=sp.run([os.environ.get('KIPY','python3'),str(a6/'test/pads.py'),str(brd)],capture_output=True,text=True)
            print(pads.stdout)
            if name=='baseline':pads.check_returncode()
print('Odd-mode differential estimate. 0.18 mm traces, 35 um Cu. No reference-plane voids.')
sys.path.insert(0,str(a6/'test'))
import impedance as z
for h,er in [(99.4,4.1),(710,4.48)]:
    for gap in (320,470,1720):
        print('height, gap um',h,gap,'ohms at 5 and 2.5 um pitch',*[round(z.solve(gap,i,height=h,er=er)[0],2) for i in (5,2.5)])
