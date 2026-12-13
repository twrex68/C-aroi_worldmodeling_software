import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.collections import PatchCollection
import numpy as np
w=json.loads(Path('../evidence/wh27/measure_r1/out/WORK_WINDOWS.json').read_bytes())['windows']
c={'D09':'#36786d','D02':'#ac4b31','D01':'#653733','D08':'#ce8e48','D17':'#54779b','D15':'#344666','D07':'#775481','D06':'#bc7483','D13':'#69a1a3','D11':'#b19769','D05':'#7f8655','D16':'#443350',None:'#abb4b4'}
area={k:sum(v['land_km2'] for v in w if v['class_id']==k)/1e6 for k in c}
fig,(ax,b)=plt.subplots(1,2,figsize=(9.6,4.6),gridspec_kw={'width_ratios':[1,1.03]})
ax.set_facecolor('#f2f6f6')
rect=[];colors=[]
for v in w:
 y,x,yy,xx=v['bbox_yx']
 rect.append(Rectangle((x,y),xx-x,yy-y))
 colors.append(c[v['class_id']])
ax.add_collection(PatchCollection(rect,edgecolor='white',linewidth=.18,facecolor=colors))
ax.set_xlim(0,8192);ax.set_ylim(7572,0);ax.set_aspect('equal')
ax.set_xticks([]);ax.set_yticks([])
for a in [ax,b]:
 for s in a.spines.values():s.set_visible(False)
ax.set_title('LP dry work windows',loc='left',fontsize=13,fontweight='bold')
b.set_title('Dry area in million km²',loc='left',fontsize=13,fontweight='bold')
for i,k in enumerate(sorted(c,key=area.get,reverse=True)):
 b.barh(i,area[k],color=c[k],height=.7)
 b.text(-1.4,i,k or 'Mixed',ha='right',va='center',fontsize=11)
 b.text(area[k]+1,i,f'{area[k]:.2f}',va='center',fontsize=11)
b.set_ylim(12.7,-.7);b.set_xlim(0,62);b.set_xticks([]);b.set_yticks([])
fig.subplots_adjust(left=.01,bottom=.03,right=.99,top=.88,wspace=.27)
fig.savefig('Footprint.png',dpi=190)
fig,ax=plt.subplots(figsize=(9.5,3.15))
for i,(label_,seconds,size) in enumerate([('Whole catchments',229.0874494,424.934739),('Coastal extensions',3200.2096153,96824.805157),('Short strips',267.5433686,11977.4895)]):
 rate=size*3600/seconds
 ax.barh(i,rate,color=['#a84932','#356c72','#537e94'][i],height=.54)
 ax.text(-3500,i,label_,va='center',ha='right',fontsize=12)
 ax.text(rate+3100,i,f'{rate:,.0f}',va='center',fontsize=12)
ax.axvline(95384.67,color='#232837',ls='--')
ax.text(95384,-.68,'60-day requirement',va='bottom',ha='center',fontsize=11)
ax.set_xlim(-66000,187000);ax.set_ylim(2.54,-1.25);ax.axis('off')
fig.subplots_adjust(left=.01,right=.99,bottom=.02,top=.96)
fig.savefig('Rates.png',dpi=165)
