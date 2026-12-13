"""Read only the rr46 selection and keep all diagnostic outputs inside this owner."""
import argparse, csv, hashlib, json, os, sys, traceback, zipfile
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
for key in ('root','work','out'):
    parser.add_argument('--'+key,type=Path,required=True)
args=parser.parse_args()
out=args.out
out.mkdir()
def failure(kind,value,tb):
    (out/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,tb)),encoding='utf8')
sys.excepthook=failure
import numpy as np
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
D=Path(__file__).parent
EV=D.parent
store=Path('F:/LP-terrain')
root=Path(os.environ['CEAROI_ROOT'])
job=out.parent.name.split('_')[0]
declared.require_inside('lp',[0,0,7572,8192],root=root)
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def write(name,obj):
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False),encoding='utf8')
def check(path,sha):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
            raise ValueError(path)
    return path
def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
receipt=read(EV/'rr46/final_r1/out/VERIFIED.json')
doc=read(check(store/receipt['index'],receipt['identity']['sha256']))
P=doc['production_readbacks']
B=doc['build_summaries']
products={r['relative_file']:r for r in table(check(store/doc['products'],
    'fbbed9f76a110ea3c3d777601828c2beab85cff951bbee7f8f6d09b5d8ea764f'))}
assert len(products)==15262
coverage=table(check(store/doc['land_coverage_table'],'759b4f5b00861270053885b2f707e1db8c67027a7db370a62cca705b99447be3'))
expected={r['block']:int(r['distinct_50m_dry_samples']) for r in coverage if int(r['distinct_50m_dry_samples'])}
assert len(expected)==307 and sum(expected.values())==485628878

def verified(name):
    return check(store/name,products[name]['sha256'])
def inventory():
    lookup=Registry(str(root)).check(dict(bbox=[0,0,7572,8192]))
    write('lookup.json',lookup)
    plain={}
    selected=set()
    for k in ('plain_interiors','meridional_plain_interiors'):
        idx=read(verified(P[k]['index']))
        selected.update(Path(x).stem for x in idx['immutable_manifests'])
    blobs={Path(k).parents[2].as_posix():k for k in products if k.endswith('.bin')}
    for name,b in B.items():
        if not (name.startswith(('coastal-plain-','coastal-catchments-','inland-plain-')) or name in selected):
            continue
        for row in read(verified(b['catalog'])):
            key=row['tile']
            assert key not in plain
            path=row.get('receiver_and_restart') or blobs['restart/'+row['block'].replace('/','-')+'/'+key]
            plain[key]=dict(path=path,source=row.get('source_tile'),block=row['block'],
                            count=row['dry_samples'],area=row['dry_area_km2'],grid=row['frame'])
    east=read(check(EV/P['eastern_plain_coastal_joins']['ownership'],
        'cbdd055299a872033a2f97687325d82ec29a523a1bf29d736ce64a4e9e3e3cc8'))['sites']
    for key,r in east.items():
        for i,t in enumerate(r['terrain']):
            if t.startswith('restart/'):
                path=t[:-4]+'.npz'
            elif 'eastern-coastal-joins' in t:
                path='restart/'+t[8:-4]+'.npz'
            else:
                path='restart/'+t.split('/')[1]+'/'+Path(t).stem.removesuffix('-50m')+'/terrain.npz'
            plain[key+'#'+str(i)]=dict(path=path,source=key,block=r['block'],
                count=r['dry_samples'] if i==0 else 0,area=r['dry_area_km2'] if i==0 else 0)
    write('plain.json',plain)
    islands={}
    for name in P['plateau_islands']['indexes']:
        for row in read(verified(name))['selected']:
            islands[row['island']]=row
    assert {r['terrain'] for r in islands.values()}=={r['terrain'] for r in P['plateau_islands']['selected']}
    write('islands.json',islands)
    other=[]
    for path,r in products.items():
        if not path.startswith('restart/') or not path.endswith(('.npz','.bin')):continue
        if r['release'] in ('24-74-coast-001','24-74-inland-bank-001') or (
            any(tag in path for tag in ('/35-65-v4/','/35-55-v1/','/19-63-v11/','/22-53-f27349b0d473/',
              '/43-32-717382a1965c/','/16-25-ls45-29c10499d2bf/','/19-58-and-19-59-ordinary-025296396fae/',
              '/north-arm-v2/','/river-banks-v1/','/ink-10-v2/','/ink-06-07-v3/','/2d691658d57c/','/P9/','/eastern-waterways/'))
            and not any(word in path for word in ['pregrade','geography','native-inputs'])):
            other.append(path)
    write('other.json',other)
    seen={}
    files=[r['path'] for r in plain.values()]+other+[r['drainage'] for r in islands.values()]
    assert len(set(files))==len(files)
    with (out/'readback.jsonl').open('x') as log:
        for k in files:
            path=verified(k)
            with zipfile.ZipFile(path) as z:
                names=tuple(z.namelist())
                if names not in seen:
                    fields={}
                    for name in names:
                        with z.open(name) as f:
                            version=np.lib.format.read_magic(f)
                            shape,_,dtype={(1,0):np.lib.format.read_array_header_1_0,(2,0):np.lib.format.read_array_header_2_0}[version](f)
                            fields[name[:-4]]=[shape,str(dtype)]
                    seen[names]=[k,fields]
                    write('types.json',list(seen.values()))
            print(json.dumps([k,path.stat().st_size]),file=log,flush=True)
    write('index.json',dict(files=len(files),plain=sum(r['count'] for r in plain.values()),
        islands=sum(r['samples'] for r in islands.values()),types=len(seen)))
if job=='inventory':
    inventory()
inv=D/'inventory_r4/out'

def plains():
    from graph import edges,fixtures,R
    fixtures()
    rows=read(inv/'plain.json')
    groups=defaultdict(list)
    for k in rows:
        parent=k
        seen=set()
        while rows[parent]['source']:
            assert parent not in seen
            seen.add(parent)
            parent=rows[parent]['source']
        groups[parent].append(k)
    def measure(key,parts):
        pieces=[]
        for k in [key]+[t for t in parts if t!=key]:
            with np.load(verified(rows[k]['path'])) as f:
                a,b=f['latitude'],f['longitude']
                if k==key:
                    north,west=a[0],b[0]
                    da,db=-np.median(np.diff(a)),np.median(np.diff(b))
                    assert da>0 and db>0
                y,x=round((north-a[0])/da),round((b[0]-west)/db)
                err=max(abs(north-(y+np.arange(len(a)))*da-a).max(),
                        abs(west+(x+np.arange(len(b)))*db-b).max())
                if err>1e-8:raise ValueError((k,'off grid',float(err)))
                land=f['land_height_m'].astype(float)
                sea=f['water_surface_m'].astype(float)
                assert land.shape==sea.shape==(len(a),len(b))
                assert not (np.isfinite(land)&np.isfinite(sea)).any()
                assert np.all(sea[np.isfinite(sea)]==0)
                pieces.append((y,x,k,land,sea))
        y0=min(p[0] for p in pieces)
        x0=min(p[1] for p in pieces)
        h=max(y+l.shape[0] for y,x,k,l,s in pieces)-y0
        w=max(x+l.shape[1] for y,x,k,l,s in pieces)-x0
        assert h*w<55000000
        z=np.full((h,w),np.nan)
        dry=np.zeros_like(z,bool)
        border=np.zeros_like(dry)
        positions={}
        for y,x,k,l,s in pieces:
            y-=y0
            x-=x0
            i,j=l.shape
            positions[k]=[y,x,i,j]
            sel=np.s_[y:y+i,x:x+j]
            valid=np.isfinite(l)|np.isfinite(s)
            overlap=np.isfinite(z[sel])&valid
            assert not (overlap&(dry[sel]|np.isfinite(l))).any(),k
            z[sel][valid]=np.where(np.isfinite(l),l,s)[valid]
            dry[sel]|=np.isfinite(l)
            border[sel][[0,-1],:]=True
            border[sel][:,[0,-1]]=True
        lat=north-(y0+np.arange(h))*da
        r,data,_=edges(key,z,dry,np.isfinite(z)&~dry,lat,R*np.deg2rad(da),db,border=border)
        r.update(packets=positions,origin=[lat[0],west+x0*db],step=[-da,db])
        assert r['dry']==sum(rows[k]['count'] for k in parts),(key,r['dry'])
        np.savez_compressed(out/(key+'.npz'),**data)
        return r
    process(groups,measure)

def process(groups,measure):
    result=[]
    with (out/'records.jsonl').open('x',encoding='utf8') as f:
        for k,v in groups.items():
            try:r=measure(k,v)
            except Exception:
                r=dict(name=k,error=traceback.format_exc())
            print(json.dumps(r,allow_nan=False),file=f,flush=True)
            result.append(r)
    write('summary.json',dict(groups=len(result),errors=sum('error' in r for r in result),
        **{k:sum(r.get(k,0) for r in result) for k in ('dry','failed','sinks','edge_samples','trapped_km2')}))
if job=='plains':plains()

def raster(path):
    import subprocess,io
    gis=root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
    data=io.BytesIO(subprocess.check_output([gis,'-B',D/'raster.py',verified(path)]))
    return np.load(data),np.load(data)

def island(k,v):
    from graph import edges,R
    aff,(land,stage)=raster(v['terrain'])
    dry=np.isfinite(land)
    wet=np.isfinite(stage)
    with np.load(verified(v['drainage'])) as f:
        np.testing.assert_allclose(aff,f['transform'],atol=1e-10,rtol=0)
        sy,sx=f['subdivision']
        native=f['native_dry']
        from scipy.ndimage import map_coordinates
        y,x=np.indices(native.shape)
        assert np.array_equal(map_coordinates(dry.astype(float),[(y+.5)*sy-.5,(x+.5)*sx-.5],order=1)>=.5,native)
        assert f['shore_stage_m']==0 and np.all(stage[wet]==0)
    assert aff[1]==aff[3]==0 and aff[4]<0
    lat=aff[5]+(np.arange(len(land))+.5)*aff[4]
    r,data,_=edges(k,np.where(dry,land,stage),dry,wet,lat,-R*np.deg2rad(aff[4]),aff[0])
    assert r['dry']==v['samples']
    r['affine']=aff.tolist()
    r['catalog_exits']=v['route']['raw_d8_exit_cells']
    np.savez_compressed(out/(k+'.npz'),**data)
    return r

if job=='islands':process(read(inv/'islands.json'),island)

if job=='charts':
    from charts import run
    run(read(inv/'other.json'),verified,out,process)
if job=='east':
    from east import run
    run(read(inv/'plain.json'),verified,out,process,
        [json.loads(line) for line in (D/'plains_r2/out/records.jsonl').read_text().splitlines()])
if job=='detail':
    from charts import run
    from graph import edges,R
    paths=read(inv/'other.json')
    run(paths,verified,out,process)
    rows=read(inv/'plain.json')
    with np.load(verified(paths[0])) as f,np.load(D/'charts_r1/out/chart0.npz') as g:
        z=f['land_height_m']
        y,x=map(int,np.unravel_index(g['sinks'][0],z.shape))
        write('bank.json',dict(row=y,col=x,lat=float(f['latitude'][y]),lon=float(f['longitude'][x]),
            height=float(z[y,x]),adjacent=z[max(0,y-1):y+2,max(0,x-1):x+2].astype(str).tolist()))
    with np.load(D/'east_r2/out/b72_35_06.npz') as g:
        rec=next(r for r in map(json.loads,(D/'east_r2/out/records.jsonl').read_text().splitlines()) if r['failed'])
        y,x=map(int,np.unravel_index(g['sinks'][0],rec['shape']))
        write('junction.json',dict(row=y,col=x,failed=g['failed'].tolist()))
    aff,(land,stage)=raster(P['eastern_plain_coastal_joins']['river_terrain'])
    with np.load(verified(paths[6])) as f:
        i,j,h,w=map(int,f['site_box'])
        assert np.array_equal(f['marine'],stage==0)
    dry=np.isfinite(land)&~np.isfinite(stage)
    assert dry.sum()==14271
    for k,r in rows.items():
        if r['block']!='24/74' or r['source']:continue
        with np.load(verified(r['path'])) as f:
            if len(f['latitude'])!=h or abs(f['longitude'][0]-(aff[2]+(j+w+.5)*aff[0]))>1e-8:continue
            assert abs(f['latitude'][0]-(aff[5]+(i+.5)*aff[4]))<1e-8
            region=np.s_[i:i+h,j+w:j+w+len(f['longitude'])]
            assert not np.isfinite(land[region]).any()
            land[region]=f['land_height_m']
            stage[region]=f['water_surface_m']
            break
    else:raise AssertionError('unbound coast')
    wet=np.isfinite(stage)
    union=np.isfinite(land)&~wet
    lat=aff[5]+(np.arange(len(land))+.5)*aff[4]
    r,data,_=edges(k,np.where(wet,stage,land),union,wet,lat,-R*np.deg2rad(aff[4]),aff[0])
    r['increment']=int(dry.sum())
    write('estuary.json',r)
    np.savez_compressed(out/'estuary.npz',**data)
if job=='remaining':
    from remaining import finish
    finish(EV,root,read,check,verified,read(inv/'other.json'),out,write,process)
if job=='verify':
    from verify import verify
    verify(D,out,read,write,verified,raster,P['eastern_plain_coastal_joins']['river_terrain'])

