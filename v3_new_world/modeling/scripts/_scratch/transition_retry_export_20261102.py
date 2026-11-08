"""Exact retained-candidate GIS delivery/readback; no terrain modification.
REUSE CHECK: GIS pilot run_pilot_v3.write_raster and crs_adapter_v2 (2026-10-02),
geometry3 pixel centers and the accepted transition's independent proof.
Use existing installed GIS environment. This is a provisional bounded product,
not uniform newly detailed terrain over the entire held contextual frame.
"""
import os,json,hashlib,contextlib
from pathlib import Path
import numpy as np
import rasterio
from pyproj import CRS
from run_pilot_v3 import write_raster
from crs_adapter_v2 import geographic_crs,affine_from_centres,write_crs
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'transition_retry_gis_20261102';work=ev/'_w_transition_retry_gis_20261102';assert out.is_dir() and work.is_dir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'export.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  cfg=read(ev/'transition_retry_profile_20261102/profile.json');gen=Path(cfg['output']);r=read(gen/'comparison/READBACK.json');assert r['engineering_pass']
  audit=read(ev/'transition_retry_audit_20261102/READBACK.json');assert audit['independent_terminal_changes']==0
  p=gen/'terrain_25m.npz';assert sha(p)==r['payload_sha256']==audit['terrain_sha256']
  with np.load(p) as d:z=d['height_m'];valid=d['valid'];assert z.dtype==np.float64
  with np.load(cfg['assembly']) as d:fine=(d['context_owner']>0).astype(np.uint8)
  gridpath=root/'v3_new_world/modeling/intermediates/rf1/world_stitch_manifest_20261001_b1/grid_and_datum.json';grid=read(gridpath)
  ge=read(out/'GEOMETRY.json');assert sha(out/'geometry_axes.npz')==ge['payload_sha256']
  assert abs(float(grid['km_per_deg'])-ge['km_per_deg'])<1e-10
  crs=geographic_crs(grid);q=read(Path(cfg['qualification']));h,w=z.shape;assert ge['qualification_sha256']==sha(Path(cfg['qualification']))
  with np.load(out/'geometry_axes.npz') as d:lat=d['lat'];lon=d['lon'];latrow=d['latrow'];lonrow=d['lonrow'];latcol=d['latcol'];loncol=d['loncol']
  transform=affine_from_centres(lon[0],lat[0],lon[1]-lon[0],lon[2]-lon[0],lat[1]-lat[0],lat[2]-lat[0])
  # Verify complete row/column coordinate axes, not just a rounded nominal pitch.
  ax,ay=transform*(np.full(h,.5),np.arange(h)+.5);bx,by=transform*(np.arange(w)+.5,np.full(w,.5))
  error=max(np.max(abs(ax-lonrow)),np.max(abs(ay-latrow)),np.max(abs(bx-loncol)),np.max(abs(by-latcol)))
  assert error<1e-8
  write_crs(out/'crs','cearoi_geographic',crs);products=[]
  metadata=dict(field='retained_25m_terrain_surface',units='m',meaning='Bounded drainage-fitted transition; held coarse surroundings retained. Fine detail extent is supplied separately.',source=str(p),source_sha256=sha(p),frame=q['frame'],status='review_candidate_not_final_terrain',vertical_datum='Cearoi mean sea level; no Earth geoid transform',native_dtype='float64',accepted_core_preservation=True)
  write_raster(out/'terrain_25m_float64.tif',z,transform,crs,valid,metadata,products)
  write_raster(out/'fine_detail_extent.tif',fine,transform,crs,valid,dict(field='fine_detail_extent',units='1',meaning='1: GIS-seeded pilot/neighbor context; 0: held coarse contextual terrain. Not a water or jurisdiction mask.',source=cfg['assembly'],source_sha256=sha(Path(cfg['assembly']))),products)
  checks=[]
  for path,expected in [(out/'terrain_25m_float64.tif',z),(out/'fine_detail_extent.tif',fine)]:
   with rasterio.open(path) as ds:
    value=ds.read(1);mask=ds.dataset_mask()>0
    assert np.array_equal(value,expected,equal_nan=True) and np.array_equal(mask,valid)
    assert ds.transform==transform and CRS.from_wkt(ds.crs.to_wkt()).equals(crs,ignore_axis_order=True)
    assert ds.tags()['AREA_OR_POINT']=='Area';assert ds.shape==(h,w)
    checks.append(dict(path=str(path),sha256=sha(path),all_values_exact=True,mask_exact=True,dtype=ds.dtypes[0],shape=list(ds.shape),overview_levels=ds.overviews(1),base_resolution_retained=True))
  save('PRODUCT_MANIFEST.json',dict(products=products,source_sha256=sha(p),grid_source=str(gridpath),grid_sha256=sha(gridpath),script_sha256=sha(Path(__file__))))
  save('READBACK.json',dict(status='EXACT_25M_GIS_EXPORT_READBACK_PASS',checks=checks,maximum_coordinate_axis_error_degrees=float(error),retained_cells=int(z.size),new_fine_detail_cells=int(fine.sum()),terrain_dtype=str(z.dtype),full_frame_drainage_proof=sha(ev/'transition_retry_audit_20261102/READBACK.json'),desktop_application_acceptance=False,layouts=0,terrain_attempts=0,limitations=['Full-resolution base rasters are exact; overview images are derived nearest-neighbor display products.','Fine-detail mask identifies the bounded GIS-seeded footprint; the remaining held context is interpolated historical terrain.','QGIS/ArcGIS application-specific visual acceptance and final terrain/novelty approval are not claimed.']))
  print('Exact float64 terrain/mask GeoTIFF readback and custom Cëaroi CRS passed',flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise

