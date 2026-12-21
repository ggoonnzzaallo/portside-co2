"""Factory estimate for Portside A5. All prices in USD. Run python3 cost.py."""
from pathlib import Path
import csv, math
from manufacturing.panel import W,H,N
# A3 planning inputs with panel geometry, first-pass four-layer budget. See README for limits.
n=(5,20,50,100)
# The board-only calculator used the 32 x 14 A0 bounding box, 0.8 mm ENIG.
# Scale the area-dependent portion only. No negotiated pricing.
raw=(18.8,43.90,47.20,52.20)
fixed=(18.60,41.6,41.6,41.6)
ratio=[W*H*math.ceil(q/N)/(q*32*14) for q in n]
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
 'Panel-area estimate for laminate and finish':per_order([f+(r-f)*a for r,f,a in zip(raw,fixed,ratio)]),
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
# Suggested 5-unit pilot uses one otherwise blank site on that panel.
# Count the other 22 parts + 86 joints, assuming no extra setup or panel fee.
witness=sum(parts[k][0] for k in list(parts)[1:7])+(107-21)*.0016
pcba=[sum(col) for col in zip(*parts.values())]
parts['Assembled board']=pcba
parts['Run total']=[p*q for p,q in zip(pcba,n)]
parts['Room below $20 per board']=[20-p for p in pcba]
parts['Illustrative per good unit with $1 guard and test at 98% yield']=[(p+1)/.98 for p in pcba]
other=[v-u for v,u in zip(pcba,parts['SCD40 C3659421'])]
parts['Sensor price ceiling for $20 good units at 98 percent with $1 finish']=[20*.98-1-v for v in other]
for price in (14.00,15.25,15.82,17.00):
 parts['Good unit if SCD40 costs $%.2f'%price]=[(v+price+1)/.98 for v in other]
with open(Path(__file__).with_name('cost.csv'),'w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['USD per unit except run total',*n])
 for key,row in parts.items():
  w.writerow([key,*[f'{x:.4f}' for x in row]])
  print(key,*[f'{x:.2f}' for x in row])


print('R5 rail-only incremental estimate $%.2f, five plus R5 $%.2f'%(witness,pcba[0]*5+witness))
with open(Path(__file__).with_name('pilot.csv'),'w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['A5 engineering budget','USD'])
 for key,total in [('Five assembled',pcba[0]*5),('Same-panel R5 without U3',witness),
                   ('Five plus R5 before any selective assembly surcharge',pcba[0]*5+witness)]:
  w.writerow([key,'%.4f'%total])
