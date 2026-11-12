"""Independent saved support, block statistics and retained-window upper bound."""
from pathlib import Path
from decimal import Decimal
import argparse,hashlib,json,sys,traceback
import numpy as np
from scipy.ndimage import label,binary_dilation
import rasterio
from rasterio.transform import Affine
from rasterio.features import rasterize
from pyproj import Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def bound(r):
 p=Path(r['path']);p=p if p.is_absolute() else R/p;assert sha(p)==r['sha256'];return p
def load(p):
 with np.load(p) as f:return {k:f[k] for k in f.files}
report_path=B/'aq12/out/REPORT.json';r=read(report_path)
for i in r['inputs']:bound(i)
lp=next(x for x in read(B/'lc12/out/REPORT.json')['sources'] if x['id']=='uruguay_lomadas')
a=load(bound(dict(path=lp['path'],sha256=lp['sha256'])));valid=a['valid'];coverage=a['image_coverage'];t=Affine(*lp['transform'][:6])
u=r['uruguay'];masks=load(bound(u['prior_masks']));saved=load(bound(u['screen']))
# Independent bitfield accumulation instead of sequential mutation.
flags=np.zeros(valid.shape,'uint16')
for i,k in enumerate(u['holds_reused']):flags|=masks[k].astype('uint16')<<i
expected=valid&coverage&(flags==0)
assert np.array_equal(expected,saved['existing_holds_survivor'])
assert np.array_equal(expected&saved['feature_query_coverage'],saved['candidate'])
count=sum(np.count_nonzero(row) for row in saved['candidate'])
assert Decimal(int(count))/1600==Decimal(str(u['query_supported_survivor_km2']))
assert count==1078784 and Decimal(1000)-Decimal(int(count))/1600==Decimal('325.76')
# A conservative polygon cover overstates, rather than understates, the extra
# area in the old 18 km source frame. Full perimeter transformed, all-touched,
# plus one 25 m cell guard for curved-edge approximation/registration.
registered=read(B/'a1_selection_confirmation_20261112/out/APPROVAL.json')['registered_frames']
old=next(f for f in registered if f['frame_id']=='uruguay_lomadas_original')
gp=bound(dict(path=old['grid_path'],sha256=old['grid_sha256']));zz=load(gp)[old['height_key']];assert np.isfinite(zz).all()
ot=Affine(*old['transform'][:6]);h,w=zz.shape;v=np.linspace(0,1,1001)
x=np.concatenate((v*w,np.full(1001,w),(1-v)*w,np.zeros(1001)))
y=np.concatenate((np.zeros(1001),v*h,np.full(1001,h),(1-v)*h))
px,py=Transformer.from_crs(old['crs_wkt'],lp['crs_wkt'],always_xy=True).transform(ot.c+x*25,ot.f-y*25)
poly=dict(type='Polygon',coordinates=[list(zip(px.tolist(),py.tolist()))])
b=(min(px)-25,min(py)-25,max(px)+25,max(py)+25)
assert b[0]>t.c and b[2]<t.c+valid.shape[1]*25 and b[1]>t.f-valid.shape[0]*25 and b[3]<t.f
envelope=rasterize([(poly,1)],out_shape=valid.shape,transform=t,all_touched=True,dtype='uint8').astype(bool)
envelope=binary_dilation(envelope,np.ones((3,3),bool))
extra=envelope&~valid
unseen=valid&~coverage
optimistic=saved['candidate']|unseen|extra
upper=sum(np.count_nonzero(row) for row in optimistic)/1600
assert upper<1000
raw=O/'retained_upper_bound.npz';np.savez_compressed(raw,legacy_guarded_cover=envelope,legacy_extra_upper=extra,unimaged_numeric=unseen,optimistic_union=optimistic)
# Recheck every recorded block independently with sorted order statistics.
bank=read(B/'bi12r2/out/BANK_REPORT.json');blocks=0
for source in r['metrics']:
 bs=next(x for x in bank['sources'] if x['id']==source['id'])
 for f,frame in zip(bs['frames'],source['frames']):
  p=bound(f['source'])
  if p.suffix=='.npz':aa=load(p);z=aa[f['height_key']];valid_local=aa.get('valid',np.isfinite(z))
  else:
   with rasterio.open(p) as ds:z=ds.read(1);valid_local=ds.read_masks(1)>0
  candidate=load(bound(f['mask']))[f['mask_key']].astype(bool);core=candidate.copy()
  if 'roles' in f:core&=load(bound(f['roles']))[f['role_key']]==1
  for metres,spec in frame['blocks'].items():
   table=read(bound(spec['evidence']));n=int(metres)//25;assert len(table)==spec['count']
   for row in table:
    y,x=row['y'],row['x'];sl=np.s_[y:y+n,x:x+n];assert valid_local[sl].all()
    assert np.count_nonzero(core[sl])==row['core_cells'] and np.count_nonzero(candidate[sl])==row['candidate_cells']
    vals=np.sort(z[sl].astype(float).ravel());q=[]
    for fraction in (.05,.95):
     pos=(len(vals)-1)*fraction;lo=int(pos);q.append(vals[lo]+(vals[min(lo+1,len(vals)-1)]-vals[lo])*(pos-lo))
    assert abs((q[1]-q[0])-row['relief_p95_minus_p05_m'])<.0001
    blocks+=1
result=dict(passed=True,producer_report_sha256=sha(report_path),independent_blocks_checked=blocks,
 uruguay_candidate_km2=count/1600,uruguay_shortfall_km2=1000-count/1600,
 unimaged_numeric_generously_credited_km2=int(unseen.sum())/1600,
 legacy_extra_guarded_upper_km2=int(extra.sum())/1600,
 retained_unchanged_holds_upper_km2=upper,unavoidable_shortfall_under_current_holds_km2=1000-upper,
 bound=dict(path=raw.relative_to(R).as_posix(),sha256=sha(raw)),
 bound_scope='All retained expanded numeric cells plus the entire legacy source frame, conservatively covered. Existing observed-cell quality holds stay fixed. All unimaged numeric cells and all extra legacy cells get full credit without screening. This is an optimistic ceiling, not qualification.',
 conclusion='Retained sources cannot reach 1000 km2 under unchanged holds. More observed quality support or evidence-backed resolution of held ambiguities is required; no threshold relaxation was performed.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
