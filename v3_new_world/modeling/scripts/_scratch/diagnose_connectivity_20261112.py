"""Read-only decomposition of the saved carver failure, no terrain candidate."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_plains_stage_v130 as P
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir()
C=B/'dcp12/candidate_r3/out';commit=read(C/'journal/commit-000001.json');blob=C/'journal'/commit['blob']['path']
assert hashlib.sha256(blob.read_bytes()).hexdigest()==commit['blob']['sha256']
with np.load(blob,allow_pickle=False) as f:d={k:f[k] for k in f.files}
shape=d['height_m'].shape;g={k:np.full(shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05,area_km2=.0025).items()}
vectors=[g[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];o=d['outlets'];result={}
for phase,key in (('initial','initial_m'),('carved','carved_m'),('filled','height_m')):
    z=d[key];filled,*_=P.network(z,g,o,np.ones(shape));delta=filled.reshape(shape)-z
    rec,_=P.E5.steepest_receivers(z.astype(float).ravel(),o.ravel(),*vectors,*shape,False)
    linked=rec>=0;drop=z.ravel()[linked].astype(float)-z.ravel()[rec[linked]]
    mask=delta>.01;labels,n=ndimage.label(mask,np.ones((3,3)))
    sizes=np.bincount(labels.ravel())[1:];largest=int(sizes.max()) if n else 0
    result[phase]=dict(raw_pits=int(np.count_nonzero((rec<0)&~o.ravel())),fill_over_1cm_cells=int(mask.sum()),
        minimum_height_m=float(z.min()),minimum_receiving_height_m=float(z[o].min()),
        cells_below_lowest_receiving_height=int(np.count_nonzero(z<z[o].min())),
        maximum_fill_m=float(delta.max()),positive_fill_volume_m3=float(np.maximum(delta,0).sum()*2500),
        largest_fill_patch_cells=largest,raw_edges_drop_at_most_1mm=int(np.count_nonzero(drop<=.001)),
        edge_drop_percentiles_m=np.percentile(drop,[0,5,50,95]).tolist())
result.update(terrain_attempts=0,source_blob_sha256=commit['blob']['sha256'],
    hypothesis='Final fill expands a numerical spill surface across depressions; quantify initialization versus dissection contribution before repair.')
(a.out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
