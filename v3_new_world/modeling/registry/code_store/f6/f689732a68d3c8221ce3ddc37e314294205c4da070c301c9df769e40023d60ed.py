"""Review completed trials at original grid nodes using bundled NumPy/Pillow only.
No physical evolution, SciPy, JIT shim or production data access is performed.
The 255-point grid spans the same 0..127 interval; [::2] is the exact original
node set. This is point sampling, not an antialiased area-average product.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parents[1]
SRC=BASE/'experiments/terrain_pilot_v1'
OUT=BASE/'experiments/terrain_pilot_common_v1'

def shade(z,g,water,lo,hi):
    dy,dx=np.gradient(z.astype(float))
    det=g['gyy']*g['gxx']-g['gyx']*g['gxy']
    gy=(dy*g['gxx']-dx*g['gxy'])/det/1000
    gx=(-dy*g['gyx']+dx*g['gyy'])/det/1000
    illum=np.zeros(z.shape)
    for az,w in [(315,.6),(45,.2),(270,.2)]:
        a=np.deg2rad(az);e=np.deg2rad(40)
        illum+=w*np.clip((-gx*np.sin(a)*np.cos(e)-gy*np.cos(a)*np.cos(e)+np.sin(e))/np.sqrt(1+gx*gx+gy*gy),0,1)
    pal=np.array([[193,210,172],[208,200,146],[167,153,127],[151,143,137],[232,230,218]],float)
    u=np.clip((z-lo)/max(hi-lo,1)*4,0,3.999);i=u.astype(int);f=u-i
    col=(pal[i]*(1-f[...,None])+pal[i+1]*f[...,None])*(.5+.7*illum[...,None])
    col[water]=[34,66,87]
    return Image.fromarray(np.uint8(np.clip(col,0,255)))

def main():
    OUT.mkdir(exist_ok=False)
    rows=[];sources=[]
    for case in ['kt_fjord','lp_volcanic','lp_himalayan','et_canyon']:
        bp=SRC/f'{case}_baseline.npz';b=dict(np.load(bp));z=b['z'];g={k:b[k] for k in ['gyy','gxy','gyx','gxx']}
        variants=[('Baseline',z)]
        arrays={'baseline':z,'water':b['water'],'held':b['held'],'movable':b['movable'],**g}
        for variant,label in [('native','Native continuation'),('refined2x','2x trial at native nodes')]:
            p=SRC/f'{case}_{variant}.npz'
            if not p.exists():continue
            trial=np.load(p)['z'];trial=trial[::2,::2] if variant=='refined2x' else trial
            assert trial.shape==z.shape
            variants.append((label,trial));arrays[variant]=trial
            d=trial-z;m=b['movable']
            rows.append({'case':case,'variant':variant,'shape':list(trial.shape),'native_node_delta_p01_p50_p99_m':np.percentile(d[m],[1,50,99]).tolist(),'native_node_delta_min_max_m':[float(d[m].min()),float(d[m].max())],'mean_abs_change_m':float(np.abs(d[m]).mean()),'held_max_abs_change_m':float(np.abs(d[b['held']]).max()),'water_max_abs_change_m':float(np.abs(d[b['water']]).max()) if b['water'].any() else None})
            sources.append({'path':str(p.relative_to(BASE)).replace('\\','/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        sources.append({'path':str(bp.relative_to(BASE)).replace('\\','/'),'sha256':hashlib.sha256(bp.read_bytes()).hexdigest()})
        lo,hi=np.percentile(z[~b['water']],[1,99]);canvas=Image.new('RGB',(512*len(variants),606),(247,245,238));d=ImageDraw.Draw(canvas)
        font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
        d.text((12,6),case+' | all columns: same 128 x 128 physical nodes, lighting and elevation palette',fill='#222222',font=font)
        for i,(label,a) in enumerate(variants):
            d.text((512*i+12,32),label,fill='#222222',font=font)
            canvas.paste(shade(a,g,b['water'],lo,hi).resize((512,512),Image.Resampling.NEAREST),(512*i,60))
        d.text((12,580),'AUDIT ONLY | point sampling, not area averaging | no new terrain evolution in this comparison',fill='#222222',font=font)
        canvas.save(OUT/f'{case}_common_comparison.png')
        np.savez_compressed(OUT/f'{case}_common_nodes.npz',**arrays)
    result={'method':__doc__,'runtime':{'python':sys.version,'numpy':np.__version__},'sources':sources,'results':rows}
    (OUT/'results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('COMMON_NODE_COMPARISONS',4,'COMPLETED_VARIANTS',len(rows))

if __name__=='__main__':main()
