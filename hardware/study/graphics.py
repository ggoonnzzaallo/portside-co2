"""Figures for the A0 engineering note. Run thermal.py --plot to regenerate."""
from pathlib import Path
import csv
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon
from matplotlib.colors import LinearSegmentedColormap,Normalize
here=Path(__file__).resolve().parent
ink='#152f37'; slate='#45616a'; teal='#04776c'; lime='#c9ee94'; orange='#c34d30'; bg='#f6f8f6'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':slate,
 'xtick.color':slate,'ytick.color':slate,'font.size':10,'axes.linewidth':.7,'axes.edgecolor':'#b8c8cc',
 'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':160,'svg.fonttype':'none'})
def txt(fig,x,y,s,size=11,color=ink,bold=False,ha='left'):
    fig.text(x,y,s,fontsize=size,color=color,fontweight='bold' if bold else 'normal',ha=ha,va='center')
def box(a,x,y,w,h,c,r=0.3,z=1,edge='none',lw=.7):
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={r}',facecolor=c,edgecolor=edge,linewidth=lw,zorder=z))
def save(fig,name):
    fig.savefig(here/name,facecolor=bg)
    plt.close(fig)
def plot_heat(maps,trace,rows):
    fig=plt.figure(figsize=(11.4,7.5))
    txt(fig,.055,.94,'PORTSIDE    /    A0     •     THERMAL STUDY',10,teal,True)
    txt(fig,.055,.878,'How much of the Mac’s heat reaches the sensor?',20,ink,True)
    txt(fig,.055,.823,'Bare board  ·  22 °C room  ·  5 s sampling in maps  ·  18 µm inner copper assumed  ·  Uncalibrated model',10.5,slate)
    cmap=LinearSegmentedColormap.from_list('temp',['#123c58','#17697d','#21a398','#9dd58c','#fae58d','#f69756','#ae3d32'])
    vmin,vmax=25,40
    for i,m in enumerate(maps):
        left=.055+.469*i
        txt(fig,left,.755,['Cool port   /   26 °C','Warm port   /   40 °C'][i],13,ink,True)
        txt(fig,left+.409,.755,'U3  %.1f °C'%rows[0][i+1],12,teal,True,'right')
        a=fig.add_axes([left,.456,.41,.28]);a.set_axis_off()
        a.imshow(m,extent=(-.96,30.6,7,-7),cmap=cmap,vmin=vmin,vmax=vmax,interpolation='nearest')
        for x,y,w,h,name in [(10,-.975,4.4,5,'USB'),(10,4.5,2,2.9,'LDO'),(24,0,10.1,10.1,'U3')]:
            box(a,x-w/2,y-h/2,w,h,'none',.13,2,'#ffffff',.85)
            a.text(x,y,name,ha='center',va='center',weight='bold',fontsize=8 if name!='LDO' else 6,color=ink,zorder=4,
                   bbox=dict(facecolor='#ffffffdf',edgecolor='none',boxstyle='round,pad=.2'))
    ca=fig.add_axes([.055,.416,.38,.015])
    cb=fig.colorbar(mpl.cm.ScalarMappable(norm=Normalize(vmin,vmax),cmap=cmap),cax=ca,orientation='horizontal',ticks=[25,28,31,34,37,40])
    cb.ax.tick_params(labelsize=9,length=2);cb.outline.set_visible(False)
    txt(fig,.524,.414,'Color shows the top PCB layer in °C.',10,slate)
    txt(fig,.524,.38,'U3 labels give the modeled sensor package temperature.',9,slate)
    ax=fig.add_axes([.096,.104,.51,.195],facecolor=bg)
    ax.axvspan(15,35,color='#f6eadd')
    for k,c in [(1,'#798891'),(2,orange),(3,teal)]:
        ax.plot(trace[:,0]/60,trace[:,k],color=c,lw=2 if k>1 else 1.5,ls='-' if k>1 else '--')
    ax.set(xlim=(0,50),ylim=(21,41),xticks=[0,5,15,25,35,45,50],yticks=[22,26,30,34,38],ylabel='°C',xlabel='Minutes')
    ax.grid(axis='y',alpha=.2)
    txt(fig,.057,.332,'Port shell',10,'#697b85',True);txt(fig,.18,.332,'Sensor every 5 s',10,orange,True);txt(fig,.375,.332,'Sensor every 30 s',10,teal,True)
    txt(fig,.653,.328,'Sensor swing from host',11,ink,True)
    for i,t in enumerate(['A0 with slot','Solid FR-4, narrow traces','Solid ground plane']):
        y=.264-i*.064
        txt(fig,.653,y,t,9.5,slate);txt(fig,.94,y,'%.2f °C'%rows[i][5],10,ink,True,'right')
        fig.add_artist(Rectangle((.653,y-.026),.282*rows[i][5]/4,.008,transform=fig.transFigure,color=[teal,'#45988c','#9d714b'][i],lw=0))
    txt(fig,.653,.059,'Temperature alone cannot predict ppm error.',9,slate)
    save(fig,'Portside-heat.png')
    layout()
def layout():
    with open(here/'placement.csv') as f:
        xyz={r['ref']:tuple(float(r[v]) for v in ('x','y')) for r in csv.DictReader(f)}
    with open(here.parent/'CPL.csv') as f:
        old={r['Designator']:(float(r['Mid X'][:-2])-120,-float(r['Mid Y'][:-2])-90) for r in csv.DictReader(f)}
    old.update(TP1=(2,-5.55),TP2=(4.05,-5.55),TP3=(13,-5.55))
    fig=plt.figure(figsize=(11.4,6.15))
    txt(fig,.047,.93,'PORTSIDE   /   PACKAGING STUDY',10,teal,True)
    txt(fig,.047,.858,'Move the sensor alongside the laptop',21,ink,True)
    txt(fig,.95,.856,'~37% less overhang',15,teal,True,'right')
    txt(fig,.047,.795,'Top view of the left edge, same scale. The front of the laptop is toward the bottom.',10.5,slate)
    for i,parts in enumerate([old,xyz]):
        left=.047+.473*i
        txt(fig,left,.713,['A0   /   Routed','Side layout   /   Placement only'][i],13,ink,True)
        a=fig.add_axes([left,.14,.427,.535]);a.set_aspect('equal');a.set_axis_off()
        a.set_xlim(-36.7,10.8);a.set_ylim(22,-10)
        box(a,0,-10,14,32,'#d8dfdf',.6)
        box(a,.06,-10,.32,32,'#96a8ab',.1)
        a.text(5.4,6,'MacBook',rotation=90,ha='center',va='center',fontsize=11,color=slate)
        a.text(8.5,6,'front  ↓',rotation=90,ha='center',va='center',fontsize=9,color=slate)
        off=[2.9,4.75][i];w=[30.6,16.5][i];end=[7,19.50][i];top=[-7,-7.25][i]
        box(a,-off-1.7,-4.14,off+1.72,8.28,'#9fafb5',.22)
        box(a,-off-1.7,-3.9,off+1.72,6.9,'#becbd0',.22)
        box(a,-off-1.0,-4.2,.35,8.4,'#899da4',.12)
        box(a,-off-w,top,w,end-top,'#154e43',1,2)
        if not i:box(a,-off-17.35,-5.6,1.2,11.2,bg,.6,3)
        else:
            a.plot([-off-w+.42,-off-.42],[7,7],lw=1.2,color=lime,dashes=(2,2),zorder=4)
        for r,(x,y) in parts.items():
            x,y=-off-x,-y
            if r.startswith('TP'):
                if r not in ('TP4','TP5'):a.add_patch(Circle((x,y),.53,color='#f1cb6a',zorder=4))
            elif r=='U3':
                box(a,x-5.05,y-5.05,10.1,10.1,'#8fa3af',.45,4)
                box(a,x-4.77,y-4.77,9.54,9.54,'#273541',.28,5)
                box(a,x-4.37,y-4.37,8.74,8.74,'#f3f4f1',.19,6)
                a.text(x,y,'CO₂',fontsize=10,weight='bold',ha='center',va='center',zorder=7)
            elif r in ('U1','U2','D1'):
                ww,hh,n,pitch={'U1':(4.4,5,7,.65),'U2':(1.7,2.9,3,.95),'D1':(1.7,2.9,3,.95)}[r]
                for side in [-1,1]:
                    for z in range(n):
                        if r=='U2' and side<0 and z==1: continue
                        box(a,x+side*(ww/2+.33)-.48,y+(z-(n-1)/2)*pitch-.15,.96,.30,'#bcc6c5',.03,4)
                box(a,x-ww/2,y-hh/2,ww,hh,'#203036',.23,5)
                if r=='U1': a.text(x,y,'USB',fontsize=7.5,color='white',ha='center',va='center',zorder=6)
            else:
                ww,hh=(.84,2.3) if r in ('C1','C2') else (.56,1.34)
                box(a,x-ww/2,y-hh/2,ww,hh,'#c0c6c8',.08,5)
                box(a,x-ww/2,y-hh*.27,ww,hh*.54,'#bc9372' if r.startswith('C') else '#1d2728',.08,6)
        if i:
            a.annotate('Narrow copper\nacross this strip',xy=(-19.1,7),xytext=(-35.6,9.6),
                arrowprops=dict(arrowstyle='-',color=teal,lw=1.2),color=teal,fontsize=9.3)
        yy=15.0 if not i else -9
        x0=-w-off
        a.plot([x0,x0,0,0],[yy-.55,yy,yy,yy-.55],color=teal,lw=1.4)
        a.text(x0/2,yy,'  ~%.1f mm  '%(-x0),color=teal,weight='bold',size=11,ha='center',va='center',bbox=dict(facecolor=bg,pad=.4,edgecolor='none'))
        txt(fig,left,.114,['30.6 × 14 mm body   ·   Molex straddle plug','16.5 × 26.75 mm body   ·   HRO surface-mount plug'][i],10,ink,True)
    txt(fig,.047,.045,'Estimated projection assumes 6.5 mm insertion. Confirm seating, desk clearance and access to the neighboring port on hardware.',9,slate)
    save(fig,'Portside-fit.png')
if __name__=='__main__':layout()
