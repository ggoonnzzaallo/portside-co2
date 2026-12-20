"""Factory estimate for Portside A2. All prices in USD. Run python3 cost.py."""
from pathlib import Path
import csv
# 20 Dec 2026 public catalog, first-pass four-layer budget. See README for limits.
n=(5,20,50,100)
# The board-only calculator used the 32 x 14 A0 bounding box, 0.8 mm ENIG.
# Scale the area-dependent portion only. No negotiated pricing.
raw=(18.8,43.90,47.20,52.20)
fixed=(18.60,41.6,41.6,41.6)
ratio=34.1*12.8/(32*14)
def flat(cost): return [cost]*4
def per_order(prices):return [p/q for p,q in zip(prices,n)]
parts={
 'SCD40 C3659421':[15.8185,15.6117,15.2552,14.9442],
 'USB plug C840338':[.9248,.7359,.6415,.5487],
 'CH32X033F8P6 C19268290':[.4966,.3892,.3436,.2866],
 'Two TLV75533 C404027':[.2424,.2424,.1910,.165], # 200 devices reach 150+ tier
 'USBLC6 C7519':[.1614,.1614,.1269,.1269],
 '14 passives allowance':flat(.16),
 'Three Kento LEDs C2286 C2287 C12624 allowance':flat(.09),
 'Estimated laminate and finish':per_order([f+(r-f)*ratio for r,f in zip(raw,fixed)]),
 'Setup plus stencil':per_order(flat(25.56+8.21)),
 '16 feeders':per_order(flat(16*1.53)),
 'Fixture':per_order([16.42,16.42,24.63,41.04]),
 'X-ray U3':[1.64,.82,.82,.49],
 'Review and packing':per_order(flat(.45+.51)),
 'SMT 107 joints with conservative bulk minimum':[107*.0016]*3+[.48],
}
bom=list(csv.DictReader(open(Path(__file__).with_name('BOM.csv'))))
assert len(bom)==16 and len(set(row['LCSC Part #'] for row in bom))==16
assert sum(len(row['Designator'].split(',')) for row in bom)==23
pcba=[sum(col) for col in zip(*parts.values())]
parts['Assembled board']=pcba
parts['Run total']=[p*q for p,q in zip(pcba,n)]
parts['Room below $20 per board']=[20-p for p in pcba]
parts['Illustrative per good unit with $1 guard and test at 98% yield']=[(p+1)/.98 for p in pcba]
with open(Path(__file__).with_name('cost.csv'),'w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['USD per unit except run total',*n])
 for key,row in parts.items():
  w.writerow([key,*[f'{x:.4f}' for x in row]])
  print(key,*[f'{x:.2f}' for x in row])

