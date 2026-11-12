"""Read saved Uruguay support and existing full-frame quality flags only."""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
from scipy.ndimage import label
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
land=next(r for r in read(B/'lc12/out/REPORT.json')['sources'] if r['id']=='uruguay_lomadas')
p=R/land['path'];assert sha(p)==land['sha256']
with np.load(p) as a:valid=a['valid'];coverage=a['image_coverage'];old=a['historical_fit_mask']
mp=B/'uruguay_final_mask_r2_20261111/out/proposal_masks.npz'
ir=read(B/'uruguay_final_mask_r2_20261111/out/REPORT.json');assert sha(mp)==ir['masks_sha256']
with np.load(mp) as a:masks={k:a[k] for k in a.files}
base=valid&coverage
rows=[]
for k,m in masks.items():
 assert m.shape==valid.shape
 rows.append(dict(key=k,dtype=str(m.dtype),full_km2=np.count_nonzero(m)/1600,
  supported_overlap_km2=np.count_nonzero(base&m.astype(bool))/1600))
result=dict(source=land,mask_source=dict(path=mp.relative_to(R).as_posix(),sha256=sha(mp)),
 numeric_km2=np.count_nonzero(valid)/1600,image_supported_km2=np.count_nonzero(base)/1600,
 historical_in_frame_km2=np.count_nonzero(old)/1600,mask_fields=rows,
 limitation='Coverage/flag diagnosis only; no new mask or qualification.')
g,n=label(base,np.ones((3,3),bool));sizes=np.sort(np.bincount(g.ravel())[1:])[::-1]/1600
result['image_supported_components']=int(n);result['largest_image_supported_components_km2']=sizes[:10].tolist()
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
