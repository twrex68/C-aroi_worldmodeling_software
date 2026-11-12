"""Check saved provisional cuts independently, without admitting them."""
from pathlib import Path
import argparse,json,hashlib,sys,traceback
import numpy as np
from scipy.ndimage import binary_dilation,binary_erosion,label
import rasterio
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
p=B/'a1_binding_remaining_masks_20261112/out/REPORT.json';report=read(p);checks=[]
def disk(r):
    y,x=np.ogrid[-r:r+1,-r:r+1];return x*x+y*y<=r*r
for row in report['results']:
    assert sha(R/row['path'])==row['sha256'] and sha(R/row['mask_path'])==row['mask_sha256']
    with rasterio.open(R/row['path']) as ds:z=ds.read(1);v=ds.read_masks(1)>0;t=ds.transform
    with np.load(R/row['mask_path']) as f:m={k:f[k] for k in f.files}
    cut_specs=[('prior_50m',m['prior_frames'],2),('manual_100m',m['manual'],4),('water_150m',m['standingwater']|m['wetland'],6),('road_100m',m['roadlink'],4),('invalid_150m',~v|(z<=0),6),('dark_75m',m['dark'],3),('bright_75m',m['bright'],3)]
    expected=np.ones(z.shape,bool)
    for key,raw,radius in cut_specs:
        cut=binary_dilation(raw,disk(radius));assert np.array_equal(cut,m[key]);assert int((expected&cut).sum())/1600==row['removed_sequential_km2'][key];expected&=~cut
    edge=~binary_erosion(m['coverage'],disk(4));assert np.array_equal(edge,m['edges_100m']);expected&=~edge
    groups,n=label(expected,np.ones((3,3),bool));sizes=np.bincount(groups.ravel());small=sizes<1600;small[0]=False;assert np.array_equal(small[groups],m['small']);expected&=~small[groups]
    assert np.array_equal(expected,m['candidate']) and expected.sum()/1600==row['candidate_km2'] and np.isfinite(z[expected]).all()
    for image in row['images']:
        assert sha(R/image['path'])==image['sha256']
        with Image.open(R/image['path']) as im:rgb=np.asarray(im.convert('RGB'))
        mx=rgb.max(axis=2);labs,n=label(mx<55);sizes=np.bincount(labs.ravel());large=sizes>=40;large[0]=False
        yy,xx=np.nonzero(large[labs]|(mx>=200));west,south,east,north=image['bounds_utm'];rr=np.floor((t.f-north+(yy+.5)*5)/25).astype(int);cc=np.floor((west-t.c+(xx+.5)*5)/25).astype(int);assert not expected[rr,cc].any()
    checks.append(dict(id=row['id'],candidate_km2=row['candidate_km2'],saved_mask_sha256=row['mask_sha256']))
bound=read(B/'a1_binding_verify_r2_20261112/out/REPORT.json');optimistic=bound['optimistic_current_path_upper_km2']+sum(x['candidate_km2'] for x in checks)
assert optimistic<7774
result=dict(passed=True,report_sha256=sha(p),checks=checks,candidate_km2=sum(x['candidate_km2'] for x in checks),optimistic_capacity_with_all_candidates_credited_without_losses_km2=optimistic,minimum_remaining_shortfall_km2=7774-optimistic,layouts=0,newly_admitted_km2=0,limitations='Saved-cut and raw-image checks only; candidate morphology and author-confirmation plates remain pending. This preserves the current conservative screens, not proof that every held Spanish cell is intrinsically unsuitable.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
