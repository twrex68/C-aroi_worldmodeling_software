"""One full-domain component review layout, requires a separate layout allowance.
REUSE CHECK: saved immutable component stages and verified raw receiver graph.
No regeneration, hidden smoothing, fake geographic locator or source mosaic.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource

R=Path(__file__).resolve().parents[4]
B=R/'ChatGPT/world_model/evidence/LP_R04_20261025/dcp12'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
a.out.mkdir(parents=True,exist_ok=False)
c=B/'candidate_r3/out';s=read(c/'REPORT.json');v=read(B/'verify_r1/out/REPORT.json')
assert v['passed'] and v['candidate_report_sha256']==sha(c/'REPORT.json')
record=read(c/'journal/commit-000001.json');f=c/'journal'/record['blob']['path'];assert sha(f)==v['checkpoint_blob_sha256']
with np.load(f,allow_pickle=False) as data:d={k:data[k] for k in data.files}
fig,axes=plt.subplots(2,3,figsize=(18,12),layout='constrained')
extent=(0,12.8,0,12.8);low=min(float(d[k].min()) for k in ('initial_m','carved_m','height_m'))
high=max(float(d[k].max()) for k in ('initial_m','carved_m','height_m'))
light=LightSource(315,45)
for ax,key,title in zip(axes[0],('initial_m','carved_m','height_m'),('Initial reference-conditioned field','After geometric dissection','After explicit drainage conditioning')):
    rgba=light.shade(d[key],cmap=plt.get_cmap('terrain'),vert_exag=1,dx=50,dy=50,vmin=low,vmax=high,blend_mode='overlay')
    ax.imshow(rgba,extent=extent,origin='upper');ax.set_title(title,fontsize=12)
    ax.contour(d['authored_fixed'],levels=[.5],colors=['magenta'],linewidths=.6,extent=extent,origin='upper')
sm=plt.cm.ScalarMappable(norm=plt.Normalize(low,high),cmap='terrain')
fig.colorbar(sm,ax=list(axes[0]),shrink=.65,label='Manufactured elevation (m), common scale')
ax=axes[1,0];im=ax.imshow(d['conditioning_delta_m'],origin='upper',extent=extent,cmap='magma',vmin=0,vmax=float(d['conditioning_delta_m'].max()))
ax.set_title('Conditioning raises: all cells shown');fig.colorbar(im,ax=ax,shrink=.7,label='Raise (m)')
ax=axes[1,1];z=d['height_m'];rec=d['receiver'].ravel();acc=np.ones(z.size)
for cell in np.argsort(-z.ravel()):
    if rec[cell]>=0:acc[rec[cell]]+=acc[cell]
channel=acc.reshape(z.shape)*.0025>=.1
ax.imshow(np.where(channel,1.,np.nan),extent=extent,origin='upper',cmap='Blues',vmin=0,vmax=1)
ax.contour(d['authored_fixed'],levels=[.5],colors=['magenta'],linewidths=.8,extent=extent,origin='upper')
ax.contour(d['measurement_mask'],levels=[.5],colors=['black'],linewidths=.7,extent=extent,origin='upper')
ax.plot([0,12.8],[0,0],color='cyan',lw=4,label='Declared receiving boundary')
ax.plot([],[],color='magenta',label='Fixed prescribed channel');ax.plot([],[],color='black',label='Measurement domain')
ax.plot([],[],color='blue',label='Raw drainage, area >= 0.1 km2');ax.legend(fontsize=8,loc='upper left')
ax.set_title('Controls and verified raw drainage')
for ax in list(axes[0])+list(axes[1,:2]):
    ax.set_xlabel('Local east (km)');ax.set_ylabel('Local north (km)');ax.set_xlim(0,12.8);ax.set_ylim(0,12.8)
    ax.plot([.7,2.7],[.6,.6],color='black',lw=3);ax.text(1.7,.85,'2 km',ha='center',fontsize=8,
        bbox=dict(facecolor='white',alpha=.8,edgecolor='none'))
ax=axes[1,2];ax.axis('off')
lines=['MANUFACTURED COMPONENT, NOT LISHAN/PALANTINE','',
    'Full 12.8 x 12.8 km domain, retained 50 m cells.',
    'No Earth coordinates or geographic locator apply.',
    'Magenta channel and context edges remain exact.',
    'No raw interior pits; every cell reaches an outlet.','',
    'Final measurements / observed bank ranges:']
for key,row in s['reference_comparisons'].items():
    lo,hi=row['bounds'];lines.append(f"{key}: {row['value']:.3f} / {lo:.3f}-{hi:.3f}")
lines+=['','Conditioning: 4,285 cells raised, maximum 35.49 m.',
    'This substantial correction needs scrutiny.',
    'Range overlap does not certify terrain morphology.',
    'No calibrated erosion, climate cycle or novelty gate.',
    'Inspect whether carving and filling retain organized',
    'rolling terrain before adapting a real unit.']
ax.text(0,1,'\n'.join(lines),va='top',fontsize=10,linespacing=1.55)
fig.suptitle('A1 carver component: before, dissection and conditioning | Unreviewed geometry',fontsize=17)
target=a.out/'REVIEW.png';fig.savefig(target,dpi=160);plt.close(fig)
(a.out/'RENDER.json').write_text(json.dumps(dict(layouts=1,image_sha256=sha(target),
    candidate_report_sha256=sha(c/'REPORT.json'),scientific_acceptance=False),indent=2)+'\n',encoding='utf-8')
