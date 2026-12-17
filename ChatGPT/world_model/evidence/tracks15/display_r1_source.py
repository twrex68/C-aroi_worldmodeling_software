from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')
import hashlib
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0,str(W/'loop/canyon_references'))
from measure import paint
def get(r):
    p=next(root/r['path'] for root in [W.parents[1],R] if (root/r['path']).exists())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
    return np.load(p)
def walk(o):
    if isinstance(o,dict):
        if 'id' in o and 'assets' in o:yield o
        for v in o.values():yield from walk(v)
    elif isinstance(o,list):
        for v in o:yield from walk(v)
report=[]
for item in walk(read(W/'profiles/lp_production_manifest_v5.json')['reference_banks']):
    k=item['id']
    if k not in ['kansas_west','campina_cordoba']:continue
    a=item['assets']
    if k.startswith('campina'):
        with get(a[-1]) as f:
            z=f['height_m'].astype(float)
            m=f['candidate_landscape'].astype(bool)&(f['role']==1)
    else:
        with get(a[0]) as f,get(a[1]) as g:
            z=f['height_m'].astype(float)
            m=g[k+'_proposed'].astype(bool)
    window=next(r for r in read(D/'support_r1/out/Coverage.json') if r['mask']=='core' and r['site']==k)
    y,x=window['top_left']
    view=np.s_[y:y+1200,x:x+1200]
    z=z[view];m=m[view]&np.isfinite(z)
    assert z.shape==(1200,1200)
    def pair(field):return field.reshape(600,2,600,2)
    z50=pair(np.where(m,z,0)).mean((1,3))
    ok=pair(m).all((1,3))
    support=nd.binary_erosion(ok)
    assert (z50[support].min()>-500 and z50[support].max()<5000)
    img=paint(z50).convert('RGBA')
    img.putalpha(Image.fromarray(np.uint8(support)*255))
    file=out/(k+'.png')
    img.save(file)
    rgba=np.array(Image.open(file))
    assert np.array_equal(rgba[:,:,3]>0,support)
    s=np.s_[1:-1,1:-1]
    h=z50[s];dx=(z50[1:-1,2:]-z50[1:-1,:-2])/100;dy=(z50[2:,1:-1]-z50[:-2,1:-1])/100
    good=support[s]
    factor=1+.64*((.42*dx+.57*dy+.70)/np.sqrt(1+dx**2+dy**2)-.70)
    expected=np.uint8(np.interp(h,[0,80,200,330,500,675,900],[190,169,146,143,160,187,218])*np.clip(factor,.58,1.27))
    assert np.array_equal(expected[good],rgba[s][:,:,0][good])
    report.append(dict(site=k,top_left_25m=[y,x],support_after_gradient_pct=100*float(support.mean()),elev_p05_p50_p95_m=np.percentile(h[good],[5,50,95]).tolist(),slope_p50_p90_deg=np.percentile(np.degrees(np.arctan(np.hypot(dx,dy)))[good],[50,90]).tolist(),sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
assert len(report)==2
save('display.json',report)
