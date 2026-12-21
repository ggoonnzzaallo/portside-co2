"""Concept only. Shared dimensions for fixture review picture, transforms and cost."""
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parent
W,H=112.8,96
EDGE=19
L,B=32.4,12.8
RAIL,POCKET=6,13
SPINE=6
N=10
TABS=((3.10,1.60),(19.70,2.00))
def generate():
    assert abs(W-2*(RAIL+POCKET+L+2)-SPINE)<1e-6
    assert H==2*(10+2)+5*B+4*2 and min(W,H)>=70
    src=list(csv.DictReader(open(ROOT.parent/'CPL.csv')))
    assert len(src)==23
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-7 -13 127 122" width="1016" height="976"><rect x="-7" y="-13" width="127" height="122" fill="#f4f6fa"/>']
    def rect(x,y,w,h,c,r=0):svg.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
    def text(x,y,t,size=2,c='#112936'):svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-family="Helvetica,Arial,sans-serif">{t}</text>')
    def hole(x,y,d,c):svg.append(f'<circle cx="{x}" cy="{y}" r="{d/2}" fill="{c}"/>')
    text(0,-7,'PORTSIDE    /    A6      •      Fixture review',3.6)
    text(0,-2,'112.8 × 96 mm      /      0.8 mm FR-4      /      10 up      /      Top view      /      FOR REVIEW ONLY')
    rail='#326971'
    rect(0,0,W,10,rail);rect(0,H-10,W,10,rail)
    for x in (0,53.4,W-6):rect(x,10,6,H-20,rail)
    for x,y in [(5,5),(W-5,5),(5,H-5),(W-5,H-5)]:hole(x,y,2,'white')
    for x,y in [(16,5),(W-16,5),(16,H-5)]:
        # Outer edge AND inner route channel, after subtracting the radius
        # of the reserved clean area. Mask opening diameter is 2 mm.
        assert min(x,W-x,y,H-y,abs(y-10),abs(y-(H-10)))-1.5>=3.35
        hole(x,y,3,'#19444e');hole(x,y,2,'#c7d5d6');hole(x,y,1,'#ffcc76')
    for m in (False,True):
        for k in range(6):
            for u,width in TABS:
                x=EDGE+u
                rect((W-x if m else x)-width/2,10+14.8*k,width,2,'#cf8138')
    rows=[]
    for m in (False,True):
        edge=W-EDGE if m else EDGE
        direction=-1 if m else 1
        for k in range(5):
            cy=18.4+14.8*k
            label='LR'[m]+str(k+1)
            rect(edge-L if m else edge,cy-6.4,L,B,'#172f3a',1)
            rect(edge if m else edge-11.25,cy-4.175,11.25,8.35,'#abb6c3',.38)
            rect(edge+direction*26.35-5.05,cy-5.05,10.1,10.1,'#edf4f6',.65)
            text(edge+direction*11-1.55,cy+.87,label,2.7,'white')
            for row in src:
                x=float(row['Mid X'][:-2])-120
                y=-float(row['Mid Y'][:-2])-90
                a=edge+direction*x;b=cy+direction*y
                if row['Designator']=='J1':
                    assert min(a,W-a)-6.8-RAIL>=1.7499
                    hole(a,b,.85,'#c04047')
                else:assert EDGE<a<W-EDGE and 12<=b<=84
                rows.append([label,row['Designator'],round(a,4),round(b,4),(int(row['Rotation'])+180*m)%360])
    assert len(rows)==N*23
    text(0,101,'Grey plugs point outwards. Red dots mark nominal body centers. Orange webs are solid tabs.',2)
    text(0,105,'End rails 10 mm, sides 6 mm    •    Router lanes 2 mm    •    Plug pockets 13 mm    •    Tip clearance 1.75 mm',2)
    (ROOT/'Panel.svg').write_text('\n'.join(svg+['</svg>']))
    with open(ROOT/'Overlay-only.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Site','Ref','X right from left mm','Y down from top mm','CCW deg'])
        w.writerows(rows)
    # DFM reference only. No production panel file is supplied.
    pilot=[r for r in rows if r[0][0]=='L' or (r[0]=='R5' and r[1]!='U3')]
    assert len(pilot)==5*23+22 and sum(row[1]=='U3' for row in pilot)==5
    with open(ROOT/'Pilot-sites.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Suggested site','Populate','Omit','Purpose'])
        for site in sorted(set(r[0] for r in rows)):
            w.writerow([site,23 if site[0]=='L' else 22 if site=='R5' else 0,
                        '' if site[0]=='L' else 'U3' if site=='R5' else 'All',
                        'Complete' if site[0]=='L' else 'Unloaded rail test' if site=='R5' else 'Spare PCB'])
    print(len(rows),'overlay locations from native CPL. Pilot L1–L5 full and R5 sensor omitted, subject to approval.')
if __name__=='__main__':generate()
