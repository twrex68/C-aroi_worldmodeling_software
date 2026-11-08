"""Complete metadata/readback from saved bank/storage evidence.
The original attempt saved both arrays before its private NumPy header API
failed. Reuse them; public header readers replace that call. No recompute.
"""
from pathlib import Path
import os,json,hashlib,zipfile,contextlib,sys,traceback
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'connected_bank_water_inventory_20261107';out=ev/'connected_bank_water_readback_20261107';work=ev/'_w_cbwr_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 geom=read(src/'DEPRESSION_GEOMETRY.json');records=geom['components']
 with np.load(src/'receiving_bank_observations.npz') as f:cover=f['known_section_limits'];known=f['known'];path=f['source_yx'];heights=f['height_m']
 assert np.isfinite(heights[known]).all() and np.isnan(heights[~known]).all()
 l8=root/'v3_new_world/modeling/intermediates/rf1/l8_routing_20260924_v16_p2d_lp';lr=read(l8/'lp_l8_report.json');lp=read(l8/'PROVENANCE.json');headers={}
 with zipfile.ZipFile(l8/'lp_l8.npz') as archive:
  for name in archive.namelist():
   with archive.open(name) as f:
    version=np.lib.format.read_magic(f)
    if version==(1,0):shape,fortran,dtype=np.lib.format.read_array_header_1_0(f)
    elif version==(2,0):shape,fortran,dtype=np.lib.format.read_array_header_2_0(f)
    else:raise ValueError('Unqualified NPY header version')
   headers[name]=dict(shape=shape,dtype=str(dtype),compressed_bytes=archive.getinfo(name).compress_size)
 report=dict(status='BANK_STORAGE_AND_WATER_INPUT_ADMISSION_DIAGNOSIS',saved_geometry_sha256=sha(src/'DEPRESSION_GEOMETRY.json'),bank_payload_sha256=sha(src/'receiving_bank_observations.npz'),components=len(records),single_spill_level_components=sum(r['level_pool_geometry_exact'] for r in records),censored_components=sum(r['bank_support_censored'] for r in records),total_capacity_m3=geom['total_capacity_m3'],deepest_components=records[:3],receiving_course_nodes=len(path),known_left_width_m_quantiles=np.quantile((120-cover[:,0])*25,[0,.05,.5,1]).tolist(),known_right_width_m_quantiles=np.quantile((cover[:,1]-120)*25,[0,.05,.5,1]).tolist(),source_cross_section_full_6km_count=int(known.all(axis=1).sum()),seasonal_water_input=dict(path=str(l8),report_sha256=sha(l8/'lp_l8_report.json'),provenance=lp,array_headers=headers,source_inputs=lr['inputs'],local_seasonal_runoff_stored=False,old_accumulated_discharge_is_new_fine_inflow=False),terrain_attempts=0,layouts=0,original_failure_preserved=True,saved_arrays_reused=True,limitations=['Known cross-section width is data coverage, not proof of natural bank containment.','Candidate6 and accepted receiving-aware source guidance are different fields; no silent substitution.','Below-sill capacity is omitted by the above-sill L8 kernel.','Open observation boundaries do not certify onward flow or authorized destinations.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps({k:v for k,v in report.items() if k not in ('seasonal_water_input','deepest_components')}),flush=True)
