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
from scipy.spatial import cKDTree
from PIL import Image
outrows=[]
assets=read(D/'screen_r1/out/assets.json')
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
def cover(name,kind,m):
    n=1200
    if min(m.shape)>=n:
        s=np.pad(m.astype('int32'),((1,0),(1,0))).cumsum(0,dtype='int32').cumsum(1,dtype='int32')
        a=s[n:,n:]-s[n:,:-n]-s[:-n,n:]+s[:-n,:-n]
        j=np.unravel_index(a.argmax(),a.shape)
        best=round(100*float(a[j])/n**2,3)
        pos=list(map(int,j))
    else:best=None;pos=None
    outrows.append(dict(site=name,mask=kind,shape=list(m.shape),area_km2=round(float(m.sum())*.000625,3),best_30km_pct=best,top_left=pos))
for item in walk(read(W/'profiles/lp_production_manifest_v5.json')['reference_banks']):
    k=item['id']
    if k not in ['kansas_west','nebraska_loess','campina_cordoba','campina_guadalete']:continue
    assert item['effective_resolution_m']==25
    a=item['assets']
    if k.startswith('campina'):
        with get(a[-1]) as z:
            m=z['candidate_landscape'].astype(bool)&np.isfinite(z['height_m'])
            cover(k,'landscape',m);cover(k,'core',m&(z['role']==1))
    else:
        with get(a[0]) as z,get(a[1]) as t:cover(k,'core',t[k+'_proposed'].astype(bool)&np.isfinite(z['height_m']))
        if k=='kansas_west':
            with get(a[2]) as z,get(a[3]) as t:cover(k,'expansion',t['proposed'].astype(bool)&np.isfinite(z['height_m']))
save('Coverage.json',outrows)
A=D.parent/'atlas14'
M=np.array(read(A/'ink_r1/out/registration.json')['map_xy1_to_source_xy'])
im=np.array(Image.open(W/'obligations/records/lp_authored_rivers_20261215/author_map.png').convert('RGB'))
water=(im[:,:,2]>190)&(im[:,:,0]<120)&(im[:,:,1]>145)
ds=nd.distance_transform_edt(~water)
raw=read(D.parent/'ms27/network_r2/out/MEGA_RIVERS.json')
analysis=[]
for e in raw['edges']:
    if e['system_id'] not in ['system-01','system-04','system-11']:continue
    p=np.array(e['native_yx'])
    if e['flow']['downstream_node']==e['from_node']:p=p[::-1]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.linspace(0,d[-1],int(d[-1])+1)
    y,x=[np.interp(t,d,a) for a in p.T]
    sx,sy=M@np.array([x/2,y/2,np.ones_like(y)])
    dist=nd.map_coordinates(ds,[sy,sx],order=1)
    analysis.append(dict(id=e['id'],start_to_water=round(dist[0],1),end_to_water=round(dist[-1],1),within_5_source_px_pct=round(100*float((dist<=5).mean()),1)))
save('blue_check.json',analysis)
