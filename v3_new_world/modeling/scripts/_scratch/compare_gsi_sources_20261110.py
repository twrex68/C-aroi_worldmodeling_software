"""Compare saved, colocated GSI layers without filling or merging their heights.
REUSE CHECK: retained probe readbacks supply byte identities and tile geometry;
this adds only the union-coverage and overlap-difference diagnostic.
"""
from pathlib import Path
import hashlib,json,os,sys
import numpy as np
from pyproj import CRS,Transformer
root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
arrays=[];rows=[];sample=None
for item in cfg['sources']:
    folder=root/item['readback'];report=read(folder/'READBACK.json')
    row=next(r for r in report['tiles'] if r['sample']['id']=='centre');p=folder/'centre.npz'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==row['saved_sha256']
    if sample is not None:assert all(row['sample'][k]==sample[k] for k in ['zoom','x','y','lat','lon'])
    sample=row['sample']
    with np.load(p) as data:arrays.append(data['height_m'])
    rows.append(dict(source=item['id'],sha256=row['saved_sha256']))
assert len(arrays)==2 and all(a.shape==(256,256) for a in arrays)
valid=[np.isfinite(a) for a in arrays];union=valid[0]|valid[1];overlap=valid[0]&valid[1]
delta=arrays[0][overlap]-arrays[1][overlap]
world=2*np.pi*6378137;step=world/(256*2**sample['zoom'])
left=-world/2+sample['x']*256*step;top=world/2-sample['y']*256*step
local=CRS.from_proj4(f'+proj=aeqd +lat_0={sample["lat"]} +lon_0={sample["lon"]} +datum=WGS84 +units=m +no_defs')
t=Transformer.from_crs(3857,local,always_xy=True)
corners=[t.transform(x,y) for x,y in [(left,top),(left+256*step,top),(left,top-256*step),(left+256*step,top-256*step)]]
assert all(abs(x)<25000 and abs(y)<25000 for x,y in corners)
result=dict(status='COLOCATED_SOURCE_DIAGNOSTIC_NOT_MERGED_TERRAIN',sources=rows,tile=sample,
    union_missing_cells=int((~union).sum()),overlap_cells=int(overlap.sum()),tile_inside_50km_view=True,
    tile_corners_aeqd_m=corners,overlap_rms_m=float(np.sqrt(np.mean(delta**2))) if delta.size else None,
    overlap_mean_m=float(delta.mean()) if delta.size else None,max_abs_difference_m=float(abs(delta).max()) if delta.size else None,
    eligible=False,merged_heights_written=False,mask_round_held=True)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
assert read(out/'READBACK.json')==json.loads(json.dumps(result))
print(json.dumps(result))
