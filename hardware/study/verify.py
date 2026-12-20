"""Check rectangles against the reserved top-mount connector area and verify the drift calculation."""
import csv
from pathlib import Path
from itertools import combinations
from paired import analyze
def overlap(a,b):
    return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])
with open(Path(__file__).with_name('placement.csv')) as f:
    boxes={r['ref']:tuple(float(r[k]) for k in ['xmin','ymin','xmax','ymax']) for r in csv.DictReader(f)}
assert len(boxes)==18
for name,(x,y,X,Y) in boxes.items():
    assert 0<=x<X<=16.5 and -19.5<=y<Y<=7.25,name
boxes['J1']=(0,-6,2.45,6)
for a,b in combinations(boxes,2):
    if (a in ('TP4','TP5'))==(b in ('TP4','TP5')):
        assert not overlap(boxes[a],boxes[b]),(a,b)
# Synthetic regression check. A 6 ppm/K effect on a 3 K change, plus slowly drifting reference offset.
samples=[]
for i,stage in enumerate(('before','hot','after')):
    d=3 if i==1 else 0
    for j in range(5):
        t=i*900+j*5
        samples.append(dict(cycle=1,stage=stage,seconds=t,package_C=28+d,ambient_C=22,
                            dut_ppm=745+6*d+t/900,reference_ppm=710))
assert list(analyze(samples))==[(1,3,18,2,6)]
print('Placement boxes clear. Paired-test synthetic check passed.')
