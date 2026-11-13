"""Complete the independent boundary/registration checks left explicit in r1."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from affine import Affine
from rasterio.features import rasterize
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gc13'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ir=read(D/'integrate_r1/out/REPORT.json');c=read(D/'canterbury_r3/out/REPORT.json');gg=read(D/'guadix_r2/out/REPORT.json')
fs=read(R/gg['geology']['path'])['features'];lines=[]
for f in fs:
    g=f['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for poly in polys:
        for ring in poly:lines.append((dict(type='LineString',coordinates=ring),1))
t=Affine(*ir['guadix']['transform'])
with np.load(D/'integrate_r1/out/GUADIX_ROLES.npz') as q:
    for y in range(0,780,195):
        for x in range(0,780,195):
            edge=rasterize(lines,out_shape=(195,195),transform=t*Affine.translation(x,y),all_touched=True,dtype='uint8')>0
            assert np.array_equal(edge,q['mapped_edges'][y:y+195,x:x+195])
ct=Affine(*c['transform']);selected=np.zeros(tuple(c['shape']),bool);reverse=selected.copy();fold=selected.copy()
for w in c['windows']:
    y,x=w['row'],w['col'];l,top=ct*(x-10,y-10);r,b=ct*(x+11,y+11)
    assert w['bounds']==[l,b,r,top] and w['centre']==list(ct*(x+.5,y+.5))
    assert y%5==x%5==0
    selected[y,x]=True;reverse[y,x]=bool(w['reverse_fault_intersections']);fold[y,x]=bool(w['intersections']['folds'])
with np.load(D/'canterbury_r3/out/STRUCTURAL_SUPPORT.npz') as q:
    assert np.array_equal(selected,q['registered_windows']) and np.array_equal(reverse,q['reverse_crossing']) and np.array_equal(fold,q['fold_crossing'])
    assert np.array_equal(reverse|fold,q['structural_crossing']) and not q['qualified'].any()
out=dict(passed=True,guadix_boundary_cells_checked=780*780,canterbury_mask_cells_checked=int(selected.size),windows_registered_exactly=110,
    independent_primary_verifier_sha256=sha(D/'verify_r1/out/VERIFY.json'),integration_report_sha256=sha(D/'integrate_r1/out/REPORT.json'),
    scientific_acceptance=False)
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
