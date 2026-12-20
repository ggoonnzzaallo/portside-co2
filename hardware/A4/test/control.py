"""Run the A4 counterfactual study with KiCad CLI, NumPy, SciPy, Pillow and rsvg-convert."""
from pathlib import Path
import csv, os, subprocess, tempfile, shutil, re
import thermal as th
from scipy.sparse.linalg import splu
import numpy as np

def continuous(src):
    # Replace the two horizontal In1 ground regions with one continuous zone.
    # KiCad refills the copper to preserve anti-pads.
    start=src.index('\n\t(zone\n')
    end=src.index('\n\t(embedded_fonts',start)
    zones=src[start:end]
    assert zones.count('\n\t(zone\n')==2
    z=next(x for x in zones.split('\n\t(zone\n')[1:] if '137.86' in x.split('(filled_polygon')[0])
    z=z.split('(filled_polygon')[0].strip().replace('137.86','152.1')
    return src[:start]+'\n\t(zone\n'+z+'\n\t)'+src[end:]

def test(here):
    rows=[]
    for full in (False,True):
        with tempfile.TemporaryDirectory() as temp:
            tmp=Path(temp)
            pcb=tmp/th.PCB.name
            pcb.write_text(continuous(th.PCB.read_text()) if full else th.PCB.read_text())
            shutil.copyfile(th.PCB.with_suffix('.kicad_pro'),pcb.with_suffix('.kicad_pro'))
            cli=os.getenv('KICAD_CLI','kicad-cli')
            subprocess.run([cli,'pcb','drc','--refill-zones','--save-board','--severity-error','--exit-code-violations','-o',str(tmp/'test.rpt'),str(pcb)],check=True)
            orig=th.PCB
            th.PCB=pcb
            files=th.plots(tmp)
            th.PCB=orig
            for spacing in (.2,.125):
                grid=th.mesh(files,step=spacing)
                A,c,air,plug,host,lights,mask=th.network(grid)
                rhs=np.stack([host,th.power(len(c),lights),th.power(len(c),lights,True),th.power(len(c),lights,True,.0005),th.power(len(c),lights,True,0)],axis=1)
                sol=splu(A,permc_spec='MMD_AT_PLUS_A').solve(rhs)
                assert abs((air+plug)@sol-rhs.sum(axis=0)).max()<1e-7
                for p,(cycle,led) in enumerate([(5,2.5),(30,2.5),(30,.5),(30,0)],1):
                    t1,t2=th.ROOM+sol[-1,p]+sol[-1,0]*np.array([4,18])
                    row=['continuous' if full else 'bridge',spacing,cycle,led,round(t1,3),round(t2,3),round(t2-t1,3)]
                    rows.append(row)
                    print(row,flush=True)
                if spacing==.125 and os.getenv('PORTSIDE_MAPS'):
                    m=np.full(mask.shape,np.nan)
                    m[mask]=(sol[:,0]*18+sol[:,2])[:mask.sum()]+th.ROOM
                    np.save(Path(os.environ['PORTSIDE_MAPS'])/('full' if full else 'bridge'),m)
    with open(here/'control.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['ground','step_mm','sampling_s','led_mA','idle_C','load_C','swing_K'])
        w.writerows(rows)
if __name__=='__main__':test(Path(__file__).resolve().parent)
