"""Independent explicit-footprint and complete-image readback.

No producer imports; category footprints use native pixel enumeration rather
than summed areas. Window checks use separable minimum filters. All cells are
checked, with product interpretation separately bound to the inspection.
"""
import argparse,hashlib,json,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,rasterio
from affine import Affine
from rasterio.warp import transform
from scipy.ndimage import minimum_filter1d
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gs13';G=R/'ChatGPT/world_model/evidence/gc13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
b=read(D/'binding_r1/out/REPORT.json');dec=read(D/'decisions_r1/out/REPORT.json')
for doc in (b,dec):
    for p in doc['inputs']:assert sha(R/p['path'])==p['sha256'],p['path']
    assert sha(R/doc['mask_path'])==doc['mask_sha256'] and doc['qualified_area_km2']==0
with np.load(R/b['mask_path']) as q:m={k:q[k] for k in q.files}
with np.load(R/dec['mask_path']) as q:dm={k:q[k] for k in q.files}
with np.load(G/'integrate_r1/out/GUADIX_ROLES.npz') as q:old={k:q[k] for k in q.files}
sr=read(D/'screening_r1/out/REPORT.json');parts=[]
for p in sr['responses']:
    assert p['status']=='RETAINED' and sha(R/p['path'])==p['sha256']
    if p['kind']=='cover':
        with np.load(R/p['path']) as q:parts.append((q['classes'],q['transform']))
native=np.hstack([v[0] for v in parts]);nt=Affine(*parts[0][1][:6]);assert native.size==b['landcover']['native_pixels']
lookup=np.zeros(256,'uint16');names=['unknown','tree','built','water','wetland','snow','crop']
for i,codes in enumerate([[0],[10],[50],[80],[90,95],[70],[40]]):lookup[codes]=1<<i
bits=np.zeros((780,780),'uint16');visits=0
for ya in range(0,780,130):
    ye=min(780,ya+130);yy,xx=np.indices((ye-ya,780));yy+=ya
    xs=np.stack([476075+50*(xx+dx) for dx in (0,0,1,1)]);ys=np.stack([4142100-50*(yy+dy) for dy in (0,1,0,1)])
    lon,lat=transform(25830,4326,xs.ravel().tolist(),ys.ravel().tolist());cx=(np.array(lon).reshape(xs.shape)-nt.c)/nt.a;cy=(np.array(lat).reshape(ys.shape)-nt.f)/nt.e
    x0=np.floor(cx.min(0)).astype(int)-1;x1=np.ceil(cx.max(0)).astype(int)+1;y0=np.floor(cy.min(0)).astype(int)-1;y1=np.ceil(cy.max(0)).astype(int)+1
    for name,val in [('x0',x0),('x1',x1),('y0',y0),('y1',y1)]:assert np.array_equal(val,m[name][ya:ye])
    v=np.zeros_like(x0,dtype='uint16')
    for dy in range(int((y1-y0).max())):
        for dx in range(int((x1-x0).max())):
            use=(y0+dy<y1)&(x0+dx<x1);rr,cc=np.where(use)
            v[rr,cc]|=lookup[native[y0[rr,cc]+dy,x0[rr,cc]+dx]];visits+=int(use.sum())
    bits[ya:ye]=v
for i,name in enumerate(names):assert np.array_equal((bits&(1<<i))!=0,m[name]),name
strict=(bits&63)!=0;assert np.array_equal(strict,m['screen_hold'])
assert np.array_equal(m['combined_hold'],strict|old['partial_hold'])
assert np.array_equal(m['landscape_context'],old['numeric']&~m['combined_hold'])
for name in ('fan_candidate','glacis_context'):assert np.array_equal(m[name],old[name]&~strict)
for row in b['summary']:
    v=m[row['role']];assert v.sum()==row['cells'] and abs(v.sum()*.0025-row['area_km2'])<1e-9
    for w in row['windows']:
        n=w['length_m']//50+1;ok=minimum_filter1d(minimum_filter1d(v.astype('uint8'),n,0,mode='constant',cval=0),n,1,mode='constant',cval=0)>0
        phase=np.zeros_like(v);step=5 if n==21 else 20;phase[::step,::step]=True
        assert ok.sum()==w['all_phase_centres'] and np.array_equal(ok&phase,m[f"{row['role']}_{w['length_m']}m"])
non_tree=(bits&61)!=0;potential=old['numeric']&~(old['partial_hold']|non_tree)
assert np.array_equal(potential,dm['potential_context_before_tree_hold']);assert np.array_equal(potential&m['tree'],dm['tree_only_uncertainty'])
assert abs(potential.sum()*.0025-dec['potential_context_before_tree_hold_km2'])<1e-9
assert not m['qualified'].any() and not dm['qualified_guadix'].any() and not dm['qualified_canterbury'].any()
rgb=np.zeros((3900,3900,3),np.uint8);owners=np.zeros((3900,3900),'uint8')
for i,p in enumerate(b['image']['tiles'],1):
    assert sha(R/p['path'])==p['sha256'];x,y,w,h=p['window'];v=np.asarray(Image.open(R/p['path']).convert('RGB'));assert v.shape==(h,w,3)
    assert not owners[y:y+h,x:x+w].any();rgb[y:y+h,x:x+w]=v;owners[y:y+h,x:x+w]=i
assert owners.min()>0 and m['image_coverage_50m'].all();crop_pixels=0
for p in b['image']['crops']:
    x,y,w,h=p['window'];assert sha(R/p['path'])==p['sha256'];assert np.array_equal(rgb[y:y+h,x:x+w],np.array(Image.open(R/p['path'])));crop_pixels+=w*h
for p in dec['remaining_registered_fan_windows']:
    x,y,w,h=p['image_window'];assert sha(R/p['path'])==p['sha256'];assert np.array_equal(rgb[y:y+h,x:x+w],np.array(Image.open(R/p['path'])));crop_pixels+=w*h
    assert m['fan_candidate_1000m'][p['row'],p['col']]
detail_pixels=tile_pixels=0;detail_reports=[]
for ident in (232,277):
    p=D/f'structural_{ident}_r1/out/REPORT.json';rep=read(p);detail_reports.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p)))
    assert sha(R/rep['image_path'])==rep['image_sha256'] and sha(R/rep['raw_png_path'])==rep['raw_png_sha256']
    h,w=rep['shape'];yy,xx=np.indices((h,w));t=Affine(*rep['transform']);east=t.c+(xx+.5)*4;north=t.f-(yy+.5)*4
    dest=np.zeros((4,h,w),'uint8');own=np.zeros((h,w),'uint16')
    for i,q in enumerate(rep['tiles'],1):
        assert q['status']=='READ' and sha(R/q['tile_path'])==q['tile_sha256'] and sha(R/q['metadata_path'])==q['metadata_sha256']
        with np.load(R/q['tile_path']) as z:data=z['rgb'];valid=z['valid']
        assert data.shape==(3,900,600) and valid.shape==(900,600);tile_pixels+=valid.size
        west,south,eastmost,top=q['bbox'];cx=np.floor((east-west)/4).astype(int);cy=np.floor((top-north)/4).astype(int)
        good=(cx>=0)&(cx<600)&(cy>=0)&(cy<900)&(own==0);ys,xs=np.where(good);take=valid[cy[ys,xs],cx[ys,xs]];ys,xs=ys[take],xs[take]
        dest[:3,ys,xs]=data[:,cy[ys,xs],cx[ys,xs]];dest[3,ys,xs]=255;own[ys,xs]=i
    with rasterio.open(R/rep['image_path']) as ds:assert ds.crs.to_epsg()==2193 and ds.transform==t and np.array_equal(ds.read(),dest)
    assert np.array_equal(np.array(Image.open(R/rep['raw_png_path'])),np.moveaxis(dest,0,-1))
    with np.load(p.parent/'image_owner.npz') as z:assert np.array_equal(z['owner'],own)
    assert (own>0).all() and own.size==rep['total_pixels'];detail_pixels+=own.size
with np.load(G/'canterbury_r3/out/STRUCTURAL_SUPPORT.npz') as q:assert np.array_equal(dm['canterbury_grassy_fold_lead']|dm['canterbury_bare_scree_fold_lead'],q['fold_crossing'])
assert dm['canterbury_grassy_fold_lead'].sum()==2 and dm['canterbury_bare_scree_fold_lead'].sum()==5
for item in b['image']['dates']:assert item['properties']['Fecha']=='2022-07'
doc=ET.parse(D/'sources_r1/out/mdt05_metadata/response.bin');text=' '.join(doc.getroot().itertext());assert 'CC-BY 4.0' in text and 'clase terreno' in text
doc=ET.parse(D/'sources_r1/out/mdt_coverage/response.bin');assert [v.attrib['code'] for v in doc.iter() if v.tag.endswith('}uom')]==['W.m-2.Sr-1']
out=dict(passed=True,complete_guadix_cells_verified=780*780,native_cover_pixels_hashed=int(native.size),explicit_native_pixel_visits=visits,
    guadix_image_pixels_verified=3900*3900,additional_exact_crop_pixels_verified=crop_pixels,canterbury_detail_pixels_verified=detail_pixels,
    canterbury_source_tile_pixels_hashed=tile_pixels,mask_and_window_arrays_verified=True,strict_context_km2=dec['strict_context_km2'],potential_context_before_tree_hold_km2=dec['potential_context_before_tree_hold_km2'],
    inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in [D/'binding_r1/out/REPORT.json',D/'decisions_r1/out/REPORT.json']]+detail_reports,
    qualified_area_km2=0,limits=['Full crop identities and all retained output pixels checked; unseen full remote COG bytes are not hashed.','Reprojection uses the established PROJ library in a separate all-corner path; classification footprint enumeration is independent.','Image interpretation and source fitness require the separately recorded scientific inspection.'])
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))
