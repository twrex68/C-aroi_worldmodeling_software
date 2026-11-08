"""Render verified context limitation and check retained native-control hashes.
Reuse inspector42/renderer2 and the original interpolation-stencil census.
No new terrain or missing-bank extrapolation.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'receiving_context_view_20261103';work=ev/'_w_rcv_20261103';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for part in iter(lambda:f.read(1048576),b''):h.update(part)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  parent=read(ev/'tributary_inventory_20261031_v3/TRIBUTARY.json');paths={p:v for p,v in parent['source_hashes'].items() if p.endswith('lp_uplift_field.npz') or p.endswith('lp_glacial.npy')}
  assert len(paths)==2
  for p,v in paths.items():assert sha(p)==v
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['layout_baseline']+ledger['new_layouts']<ledger['layout_cap']
  sections=ev/'valley_section_review_20261102_r2/sections.npz';assert sha(sections)==ledger['lateral_guidance_review']['sections_sha256']
  subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v42.py'],check=True,stdout=log,stderr=log)
  subprocess.run([sys.executable,'-B','_scratch/earth_source_inspection_20261031_v42.py','--receiving-coverage',str(ev/'receiving_admission_check_20261103'),'--surface',str(root/ledger['profile_repair_review']['surface']),'--diagnosis',str(ev/'receiving_production_audit_20261103'),'--source-sections',str(sections),'--geometry-record',str(ev/'holistic_alignment_20261102/READBACK.json'),'--slug','lp','--out',str(out/'visual')],check=True,stdout=log,stderr=log)
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(dict(status='CONTROL_HASHES_AND_DIAGNOSTIC_VIEW',source_hashes=paths,control_census=str(ev/'holistic_receiving_qualification_20261102/READBACK.json'),limits='No edited support; original field controls unchanged. Empty IDs do not alone prove all drawings absent.',layouts=1,terrain_attempts=0),f,indent=2)
 except BaseException:
  import traceback;traceback.print_exc();raise
