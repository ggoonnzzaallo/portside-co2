"""Render a same-scale comparison using the two top-surface fields from control.py."""
from pathlib import Path
import sys, csv
import numpy as np
from matplotlib import pyplot as plt, colors
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.ticker import FixedLocator
base=Path(__file__).resolve().parent
folder=Path(sys.argv[1])
rows=list(csv.DictReader((base/'control.csv').open()))
def value(g,mode,key):
    return float(next(r[key] for r in rows if r['ground']==g and r['step_mm']=='0.125' and int(r['sampling_s'])==mode and r['led_mA']=='2.5'))
fg='#112d37'; grey='#47606a'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':13,'text.color':fg,'axes.labelcolor':fg,'axes.edgecolor':'none','xtick.color':grey})
fig=plt.figure(figsize=(14,6.4),facecolor='#f8f9f6')
fig.text(.04,.895,'Portside A6    /    Heat from the USB-C port',fontsize=23,weight='bold')
fig.text(.04,.825,'Bare PCB simulation   •   22 °C room   •   40 °C connector   •   30 s sampling   •   2.5 mA LED',color=grey,fontsize=14)
cm=colors.LinearSegmentedColormap.from_list('pcb',['#186388','#168f9c','#6eb9aa','#ebd989','#ec994f','#c43c2e','#9e2231'])
for k,(g,title) in enumerate([('continuous','Continuous ground plane'),('bridge','A6   /   0.55 mm ground bridge')]):
    left=.04+.48*k
    fig.text(left,.71,title,fontsize=16,weight='bold')
    ax=fig.add_axes([left,.300,.44,.38])
    arr=np.load(folder/('full.npy' if g=='continuous' else 'bridge.npy'))
    im=ax.imshow(arr,extent=[0,32.4,12.8,0],vmin=27,vmax=40,cmap=cm,interpolation='bilinear')
    ax.set_axis_off()
    for (x,y,w,h) in [(8.95,1.15,4.4,6.5),(21.30,1.35,10.1,10.1)]:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0,rounding_size=.42",linewidth=1.1,ec='white',fc='none',alpha=.78))
    ax.text(11.15,4.45,'MCU',ha='center',va='center',color='white',size=11,weight='bold')
    ax.text(26.35,5.62,'SCD40',ha='center',va='center',color='white',size=12,weight='bold')
    ax.text(26.35,7.38,f"{value(g,30,'load_C'):.1f} °C",ha='center',va='center',color='white',size=14,weight='bold')
    ax.text(1.45,6.4,'USB-C',ha='center',va='center',rotation=90,color='white',size=11,weight='bold')
    if k:
        for y in [.1,6.82]:
            ax.add_patch(Rectangle((17.86,y),2.62,5.92,fill=False,edgecolor='white',ls='--',lw=.85,alpha=.7))
    fig.text(left,.235,f"Sensor change with laptop load    +{value(g,30,'swing_K'):.1f} °C",size=14,weight='bold')
fig.text(.04,.122,'Top copper temperature (°C)',fontsize=12,color=grey)
cb=fig.colorbar(im,cax=fig.add_axes([.30,.12,.66,.028]),orientation='horizontal',ticks=[27,29,31,33,35,37,40])
cb.ax.tick_params(length=0,pad=5,labelsize=11)
fig.text(.04,.035,'Load change assumes a 26 → 40 °C connector. Labels show modeled sensor package temperature. CO₂ error requires bench data.',fontsize=11,color=grey)
fig.savefig(sys.argv[2],dpi=155)
