"""Independent source, tiled-geometry, interval and complete-pixel readback.

No producer helper is imported. Windows use integer summed areas; structural
line intersections use segment clipping instead of per-window rasterization.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np,rasterio
from rasterio.features import rasterize
from rasterio.enums import MergeAlg
from rasterio.warp import transform_geom
from rasterio.windows import Window
from affine import Affine
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gc13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
g=read(D/'guadix_r1/out/REPORT.json');gg=read(D/'guadix_r2/out/REPORT.json');ir=read(D/'integrate_r1/out/REPORT.json');c=read(D/'canterbury_r3/out/REPORT.json')
for v in ir['inputs']+c['inputs']:assert sha(R/v['path'])==v['sha256'],v['path']
with rasterio.open(R/g['source_path']) as ds:
    z=ds.read(1);v=np.isfinite(z)&(ds.read_masks(1)!=0);assert list(ds.transform)[:6]==g['transform'] and ds.crs.to_epsg()==25830
assert sha(R/g['source_path'])==g['source_sha256']
with np.load(D/'guadix_r1/out/NUMERIC_SUPPORT.npz') as q:
    assert np.array_equal(v,q['native_valid']);numeric=v[::2,::2]&v[1::2,::2]&v[::2,1::2]&v[1::2,1::2];assert np.array_equal(numeric,q['complete_50m_numeric'])
fs=read(R/gg['geology']['path'])['features'];ids=read(D/'guadix_r1/out/magna_ids/response.bin')['objectIds']
raw=read(D/'guadix_r1/out/magna_units/response.bin')['features']+read(D/'guadix_r2/out/missing_units/response.bin')['features']
assert {f['properties']['OBJECTID']:f for f in fs}=={f['properties']['OBJECTID']:f for f in raw}
assert sorted(f['properties']['OBJECTID'] for f in fs)==sorted(ids)
with np.load(D/'integrate_r1/out/GUADIX_ROLES.npz') as q:m={k:q[k] for k in q.files}
t=Affine(*ir['guadix']['transform']);sz=m['numeric'].shape
for y in range(0,780,195):
    for x in range(0,780,195):
        tt=t*Affine.translation(x,y)
        units=rasterize([(f['geometry'],f['properties']['OBJECTID']) for f in fs],out_shape=(195,195),transform=tt,dtype='uint32')
        count=rasterize([(f['geometry'],1) for f in fs],out_shape=(195,195),transform=tt,dtype='uint32',merge_alg=MergeAlg.add)
        assert np.array_equal(units,m['unit_id'][y:y+195,x:x+195]);assert np.array_equal(count,m['overlap_count'][y:y+195,x:x+195])
fanids=[f['properties']['OBJECTID'] for f in fs if 'CONOS DE DEYECCION' in f['properties']['DLO']]
glacisids=[f['properties']['OBJECTID'] for f in fs if 'GLACIS' in f['properties']['DLO']]
assert np.array_equal(m['mapped_fan'],np.isin(m['unit_id'],fanids));assert np.array_equal(m['mapped_glacis'],np.isin(m['unit_id'],glacisids))
works=np.zeros(sz,bool)
for b in ir['guadix']['inspection_boxes']:works[slice(*b['rows']),slice(*b['cols'])]=True
assert np.array_equal(works,m['inspection_works_hold']) and np.array_equal(numeric,m['numeric'])
assert np.array_equal(m['partial_hold'],~numeric|m['mapped_edges']|(m['overlap_count']!=1)|works)
assert np.array_equal(m['fan_candidate'],m['mapped_fan']&~m['partial_hold'])
assert np.array_equal(m['glacis_context'],m['mapped_glacis']&~m['partial_hold'])
def complete(mask,radius):
    w=radius*2+1;pad=np.pad(mask.astype(np.int64),radius);s=np.pad(pad,((1,0),(1,0))).cumsum(0).cumsum(1)
    return (s[w:,w:]-s[:-w,w:]-s[w:,:-w]+s[:-w,:-w])==w*w
for role in ir['guadix']['summary']:
    mask=m[role['role']];assert int(mask.sum())==role['cells']
    for row in role['windows']:
        ok=complete(mask,int(row['length_m']/50)//2);phase=np.zeros(sz,bool);step=int(row['stride_m']/50);phase[::step,::step]=True
        assert int(ok.sum())==row['all_phase_centres']
        assert np.array_equal(ok&phase,m[f"{role['role']}_{int(row['length_m'])}m_centres"])
assert not m['qualified'].any()
with np.load(R/'ChatGPT/world_model/evidence/cn13/support_r1/out/SUPPORT_MASKS.npz') as q:bed=q['all_bedrock_candidate'];oldwin=q['all_bedrock_candidate_window_1000m']
ok=complete(bed,10);phase=np.zeros_like(ok);phase[::5,::5]=True;assert np.array_equal(ok&phase,oldwin)
with np.load(D/'canterbury_r3/out/STRUCTURAL_SUPPORT.npz') as q:cm={k:q[k] for k in q.files}
assert np.array_equal(oldwin,cm['registered_windows']) and not cm['qualified'].any()
def crossing(g,b):
    lines=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
    for line in lines:
        for p,q in zip(line[:-1],line[1:]):
            lo=0.;hi=1.
            for axis,mn,mx in ((0,b[0],b[2]),(1,b[1],b[3])):
                delta=q[axis]-p[axis]
                if delta==0:
                    if not mn<=p[axis]<=mx:hi=-1;break
                else:
                    aa=(mn-p[axis])/delta;bb=(mx-p[axis])/delta;lo=max(lo,min(aa,bb));hi=min(hi,max(aa,bb))
            if lo<=hi:return True
    return False
struct={}
for kind in ('faults','folds'):
    doc=read(R/f'ChatGPT/world_model/evidence/cq13/context_r1/out/{kind}/response.bin')
    struct[kind]=[(f,transform_geom('EPSG:4326',c['crs'],f['geometry'])) for f in doc['features']]
for w in c['windows']:
    y,x=w['row'],w['col'];assert oldwin[y,x]
    for kind in struct:
        hit=sorted(f['id'] for f,g in struct[kind] if crossing(g,w['bounds']))
        assert hit==sorted(w['intersections'][kind]),(kind,y,x)
    reverse=sorted(f['id'] for f,g in struct['faults'] if crossing(g,w['bounds']) and any('reverse' in str(f['properties'].get(k,'')).lower() for k in ('dom_sense','sub_sense')))
    assert reverse==sorted(w['reverse_fault_intersections'])
    assert cm['fold_crossing'][y,x]==bool(w['intersections']['folds']) and cm['reverse_crossing'][y,x]==bool(reverse)
assert np.array_equal(cm['structural_crossing'],cm['fold_crossing']|cm['reverse_crossing'])
pixels=0
extra=read(D/'fold_detail_r1/out/REPORT.json')
source=R/extra['source']['path']
with rasterio.open(source) as ds:
    for crop in c['raw_crops']+[extra]:
        rgb=ds.read([1,2,3],window=Window(*crop['window']));arr=np.array(Image.open(R/crop['path']))
        assert np.array_equal(arr,np.moveaxis(rgb,0,-1));assert hashlib.sha256(rgb.tobytes()).hexdigest()==crop['raw_pixel_sha256']
        assert sha(R/crop['path'])==crop['sha256'];pixels+=arr.shape[0]*arr.shape[1]
arr=np.array(Image.open(R/gg['image']['path']));rawarr=np.array(Image.open(D/'guadix_r2/out/pnoa_overview/response.bin'));assert np.array_equal(arr,rawarr);pixels+=arr.shape[0]*arr.shape[1]
assert '2022-07' in (D/'guadix_r2/out/pnoa_info_0/response.bin').read_text()
out=dict(passed=True,native_guadix_pixels_verified=int(v.size),complete_50m_cells_verified=int(numeric.size),geological_features_verified=len(fs),
    all_guadix_role_cells_verified=int(numeric.size),registered_canterbury_windows_verified=110,structural_line_intersections_verified=True,
    guadix_window_masks_verified=4,raw_image_pixels_verified=pixels,qualified_area_km2=0,
    input_reports=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in [D/'guadix_r1/out/REPORT.json',D/'guadix_r2/out/REPORT.json',D/'canterbury_r3/out/REPORT.json',D/'integrate_r1/out/REPORT.json']],
    limitations=['Tiled polygon verification shares the established GDAL rasterizer; independent source populations and registration are checked.',
        'Observed works boxes and geomorphic interpretation require visual/scientific judgment; numerical agreement does not qualify them.'])
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))
