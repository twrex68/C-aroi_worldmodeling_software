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
from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count
from world_model.evidence.reach55.sections import sections
from scipy.spatial import cKDTree
def colour(h,d):
    dy,dx=np.gradient(h,d,d)
    factor=np.clip(1+.64*((.42*dx+.57*dy+.70)/np.sqrt(1+dx**2+dy**2)-.70),.58,1.27)
    stops=[0,80,200,330,500,675,900]
    rgb=np.array([[190,188,154],[169,170,138],[146,153,125],[143,143,124],[160,154,138],[187,179,160],[218,211,191]])
    return np.clip(np.stack([np.interp(h,stops,c)*factor for c in rgb.T],axis=-1),0,255).astype('uint8')
def sample(h,xy):
    return nd.map_coordinates(h,xy,order=1,mode='nearest',output=float)
def metric(h,im,p,n):
    a,b,c,d,e,f=[sample(h,p+t*n) for t in (-5,-3,-1,1,3,5)]
    mid=sample(h,p)
    sides=[np.mean([sample(h,p+i*t*n) for t in (3,4,5)],0)-mid for i in (-1,1)]
    lit=[np.mean([sample(im,p+i*t*n) for t in (3,4,5)],0) for i in (-1,1)]
    return dict(rise=np.mean(sides,0),weak=np.minimum(*sides),contrast=np.abs(lit[0]-lit[1]),paired=((2*b>c+a)&(2*e>d+f)&(np.minimum(*sides)>0)).astype(float))
report={}
rows={}
def extract(k,z50,ok,z=None):
    ny,nx=z50.shape
    ids=np.arange(z50.size).reshape(z50.shape)
    rec=route(np.where(ok,z50,np.max(z50)+10000))
    boundary=~nd.binary_erosion(ok,np.ones((3,3)))
    seeds=boundary|(rec==ids)
    links,src,p,n,valid,lower=sections(z50,rec,seeds,0 if k!='C053' else 240,geometry=True)
    area,num=count(links,np.ones(z50.size,bool),seeds.ravel())
    assert num==z50.size
    valid&=nd.minimum_filter(ok.astype('uint8'),size=23,mode='constant').ravel()[src]>0
    p=p[:,valid];n=n[:,valid];src=src[valid]
    if k=='C053':
        center=(p[0]>=340)&(p[0]<940)&(p[1]>=340)&(p[1]<940)
        p=p[:,center];n=n[:,center];src=src[center]
    lum=np.array(paint(z50)).mean(2)
    vals=metric(z50,lum,p,n)
    if z is not None:
        rgb=colour(z,25.)
        check=colour(z50,50.)
        assert np.array_equal(check,np.asarray(paint(z50)))
        v=metric(z,rgb.mean(2),2*p+.5,2*n)
        vals.update({a+'25':b for a,b in v.items()})
    slope=np.degrees(np.arctan(np.hypot(*np.gradient(z50,50))))
    relief=nd.maximum_filter(z50,21)-nd.minimum_filter(z50,21)
    vals.update(relief=relief.ravel()[src],slope=nd.median_filter(slope,5).ravel()[src],area=area[src]*.0025,light=np.abs(.57*n[0]+.42*n[1])/np.hypot(.57,.42),y=p[0],x=p[1])
    rows[k]=vals
    report[k]=dict(stations=len(src),station_medians={a:round(float(np.median(b)),3) for a,b in vals.items() if len(b)},raw_dry_terminal_cells=int(np.count_nonzero((rec==ids)&~boundary)))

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
    prev=np.array(Image.open(D/'display_r1/out'/(k+'.png')))
    assert np.array_equal(prev[support,:3],np.array(paint(z50))[support])
    extract(k,z50,ok,np.where(m,z,0))
    rgb=colour(np.where(m,z,0),25.)
    img=Image.fromarray(rgb).convert('RGBA')
    img.putalpha(Image.fromarray(nd.binary_erosion(m).astype('uint8')*255))
    img.save(out/(k+'-25.png'))
    assert np.array_equal(np.asarray(Image.open(out/(k+'-25.png')))[:,:,:3],rgb)
f=D.parent/'profiles53/build_r2/out/SURFACE.npz'
assert hashlib.sha256(f.read_bytes()).hexdigest()==read(f.with_name('BUILD.json'))['surface']
with np.load(f) as a:extract('C053',a['ground'],~a['wet']&~a['edge'])
def features(v):
    return np.stack([np.log2(v['area'])/.5,v['slope']/1.,v['relief']/10,v['light']/.2],1)
def describe(v,i):
    return dict(n=len(i),**{a:round(float(np.mean(b[i]) if 'paired' in a else np.median(b[i])),3) for a,b in v.items() if len(i) and a not in ('y','x')})
t=rows['C053']
for k in ['kansas_west','campina_cordoba']:
    v=rows[k]
    if not len(v['area']) or not len(t['area']):continue
    tree=cKDTree(features(t))
    d,j=tree.query(features(v))
    chosen=[];used=set();cells=set()
    for i in np.argsort(d):
        cell=int(v['y'][i]//10),int(v['x'][i]//10)
        cell2=int(t['y'][j[i]]//10),int(t['x'][j[i]]//10)
        if d[i]>1 or cell in cells or cell2 in used:continue
        cells.add(cell);used.add(cell2);chosen.append(i)
    i=np.array(chosen,dtype=int)
    report[k]['matched']=dict(reference=describe(v,i),model=describe(t,j[i]),light_across=describe(v,i[v['light'][i]>=.7]),light_along=describe(v,i[v['light'][i]<.3]))
    np.savez(out/(k+'-matches.npz'),**{'ref_'+a:b[i] for a,b in v.items()},**{'lp_'+a:b[j[i]] for a,b in t.items()})
save('comparison.json',report)

