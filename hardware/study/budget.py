"""Five units for Standard single-side PCBA, USD. Substitute current prices before use."""
import csv
from pathlib import Path
# Estimate only. No quote files. Special-offer pricing can change.
common=[
 ('Bare PCBs, four layers, ENIG, 32 x 14 x 0.8 mm',1,18.80),
 ('Standard setup',1,25.56),('Stencil',1,8.21),('Feeders',10,1.53),
 ('Rigid fixtures',2,8.21),('X-ray inspection',5,1.64),
 ('Placement review',1,.45),('Packing rounded',1,.50),('Approximate SMT joints',5*80,.0016),
 ('J1 HRO TYPE-C-31-G-03 C840338',5,.9248),('U1 MCP2221A-I/ST C130462',5,3.4223),
 ('U2 TLV75533PDBVR C404027',5,.1212),('D1 USBLC6-2SC6 C7519',5,.1614),
 ('R1-R5 and C1-C4 allowance',5,.1)]
variants=[('SCD40-D-R2 C3659421',15.8185),('SCD41-D-R1 C3659362',21.0935),('SCD41-D-R2 C3659294 (unavailable)',19.3416)]
if __name__=='__main__':
    with open(Path(__file__).with_name('budget.csv'),'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Item','Qty','USD each','USD extended'])
        for name,n,u in common:w.writerow([name,n,u,f'{n*u:.4f}'])
        base=sum(n*u for _,n,u in common)
        w.writerow(['Common subtotal','','',f'{base:.4f}'])
        w.writerow([])
        w.writerow(['Install one U3 option','USD per sensor','USD per board incl fees','USD for five excl delivery'])
        for name,price in variants:
            total=base+5*price
            w.writerow([name,price,f'{total/5:.2f}',f'{total:.2f}'])
            print(name,round(total,2))
