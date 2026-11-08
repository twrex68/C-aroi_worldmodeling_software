"""Render existing support through inspector28; repair census label binding.
REUSE CHECK: district loader2 uses LP-E024 strings for numeric instance24;
the original readback's empty district_records is not a missing class control.
Keep its raw census unchanged and save the explicit binding supplement.
"""
import os,sys,subprocess,json,hashlib
from pathlib import Path
import cearoi_districts_loader_v2 as D
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';work=ev/'_w_transition_support_review_20261102';work.mkdir()
with (work/'check.log').open('x',buffering=1) as log:
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v28.py'],check=True,stdout=log,stderr=log)
 out=ev/'transition_support_review_20261102'
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v28','--support-constraints',str(ev/'transition_connected_support_20261102'),'--prior',str(ev/'transition_support_20261102'),'--placement',str(ev/'transition_projection_20261102/projection.npz'),'--source-controls',str(ev/'transition_feature_binding_20261102/READBACK.json'),'--out',str(out)],check=True,stdout=log,stderr=log)
 district=D.load_districts('lp',purpose='terrain');row=next(r for r in district['records'] if r['district_instance_id']=='LP-E024')
 result=dict(numeric_instance=24,record=row,source='cearoi_districts_loader_v2.load_districts(lp, purpose=terrain)',correction='Numeric instance24 maps to LP-E024; initial raw census remains valid, its empty district_records list was a string/integer key mismatch.',current_author_subclass='Rolling, dendritically dissected plains; live author selection and six accepted GIS examples supersede historical amplitude settings.')
 with (out/'DISTRICT_BINDING.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
