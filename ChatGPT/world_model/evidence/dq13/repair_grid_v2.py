"""Remove partial-tile averaging edges by mosaicking native pixels before warping."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from contextlib import ExitStack
import numpy as np
import rasterio
from rasterio.merge import merge
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=read(D/'masks_r1/out/REPORT.json');bbox=read(R/'ChatGPT/world_model/evidence/dv13/catalogue_r1/out/REPORT.json')['query_bbox_lonlat'];step=1/3600;bbox=[bbox[0]-step*3,bbox[1]-step*3,bbox[2]+step*3,bbox[3]+step*3]
with ExitStack() as stack:
 sources=[stack.enter_context(rasterio.open(R/h['path'])) for h in r['native_headers']]
 st=sources[0].transform; bx0=st.c+np.floor((bbox[0]-st.c)/st.a)*st.a; bx1=st.c+np.ceil((bbox[2]-st.c)/st.a)*st.a; by0=st.f-np.ceil((st.f-bbox[1])/(-st.e))*(-st.e); by1=st.f-np.floor((st.f-bbox[3])/(-st.e))*(-st.e); bbox=[bx0,by0,bx1,by1]
 low,tr=merge(sources,bounds=bbox,method='min',nodata=np.nan,dtype='float32');high,tr2=merge(sources,bounds=bbox,method='max',nodata=np.nan,dtype='float32')
 assert tr==tr2 and np.isfinite(low).all() and (low!=-999999).all();difference=float(np.max(np.abs(high-low)));assert difference==0,('Original native overlap disagreement',difference)
 native=low[0];z=np.full((1300,1300),np.nan,'float32');reproject(native,z,src_transform=tr,src_crs=sources[0].crs,src_nodata=-999999,dst_transform=Affine(*r['context_transform'][:6]),dst_crs=r['crs'],dst_nodata=np.nan,resampling=Resampling.average,num_threads=1);assert np.isfinite(z).all()
with np.load(D/'masks_r1/out/SCREENING.npz') as old:data={k:old[k] for k in old.files}
change=z-data['context_height_m'];data['context_height_m']=z;data['height_m']=z[150:1150,150:1150];data['superseded_partial_tile_average_difference_m']=change[150:1150,150:1150]
np.savez_compressed(a.out/'SCREENING.npz',**data)
report=dict(passed=True,native_overlap_max_difference_m=difference,native_crop_shape=list(native.shape),native_crop_transform=list(tr),native_crop_bounds=bbox,native_crop_sha256=hashlib.sha256(native.tobytes()).hexdigest(),changed_context_cells=int((change!=0).sum()),maximum_derived_correction_m=float(abs(change).max()),native_mosaic_min_m=float(native.min()),native_mosaic_max_m=float(native.max()),height_range_m=[float(z.min()),float(z.max())],context_cells=z.size,study_cells=data['height_m'].size,source_admissions=0,output=dict(path=(a.out/'SCREENING.npz').relative_to(R).as_posix(),sha256=sha(a.out/'SCREENING.npz')),limits=['The superseded array averaged clipped native tile edges. Original native overlaps are equal.','No native elevations altered; one 30 m mosaic is averaged onto the 50 m grid.'])
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
