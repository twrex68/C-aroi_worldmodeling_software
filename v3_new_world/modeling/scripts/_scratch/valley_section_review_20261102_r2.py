"""Extract and show lateral guidance from six already approved GIS courses.
REUSE CHECK: F88 extends F87, inspector35 extends34, accepted GIS/course hashes.
No new GIS footprint or terrain field; target shaping waits for field review.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'valley_section_review_20261102_r2';work=ev/'_w_vsr2';out.mkdir();work.mkdir()
import numpy as np
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['valley_course_review']['status']=='AUTHOR_ACCEPTED_GUIDANCE'
  assert ledger['layout_baseline']+ledger['new_layouts']<ledger['layout_cap']
  for patch in ():  # Installed producers retained; prior failure was the fixture's x-sign.
   subprocess.run([sys.executable,'-B',str(Path('_s12_patchers')/patch)],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v88 as F
  yy,xx=np.mgrid[:201,:201];z=.2*yy+.3*xx;path=np.column_stack((np.arange(50.,151.),np.full(101,100.)));distance=np.arange(101)*25.
  a,q=F.extract_earth_valley_sections(z,np.ones(z.shape,bool),path,distance,25.,half_width_m=500.,tangent_span_m=250.)
  expected=.2*path[a['course_indices'],0,None]+30.+.3*a['offset_m'][None,:]/25.
  assert np.max(abs(a['height_m']-expected))<1e-12 and q['full_bilinear_support']
  bankdir=ev/'source_extent_proposal_20261101_r2';sr=read(bankdir/'READBACK.json');profiledir=ev/'holistic_profile_scale_check_20261102';pr=read(profiledir/'READBACK.json')
  assert sha(bankdir/'source_context.npz')==sr['payload_sha256']==pr['source_sha256']
  assert sha(profiledir/'profiles.npz')==pr['payload_sha256']==ledger['valley_course_review']['profile_sha256']
  arrays={};rows=[]
  with np.load(bankdir/'source_context.npz') as bank,np.load(profiledir/'profiles.npz') as profiles:
   for record in sr['references']:
    key=record['id'];course=profiles[key+'_path'];z=bank[key+'_height_m'];mask=bank[key+'_proposed']
    data,report=F.extract_earth_valley_sections(z,mask,course[:,:2],course[:,2],25.)
    for name,value in data.items():arrays[key+'_'+name]=value
    centre=data['height_m'].shape[1]//2;assert np.array_equal(data['height_m'][:,centre],course[data['course_indices'],3])
    rows.append(dict(id=key,qualification=report,along_course_m=data['course_distance_m'].tolist(),raw_height_m_range=[float(data['height_m'].min()),float(data['height_m'].max())]))
  with (out/'sections.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  with np.load(out/'sections.npz') as saved:assert all(np.array_equal(saved[k],v) for k,v in arrays.items())
  report=dict(status='SOURCE_LATERAL_GUIDANCE_REVIEW_PENDING',source_sha256=sr['payload_sha256'],course_sha256=pr['payload_sha256'],payload_sha256=sha(out/'sections.npz'),producer_sha256=sha(F.__file__),references=rows,analytic_bilinear_fixture_pass=True,exact_course_centre_heights=True,exact_saved_readback=True,layouts=1,terrain_attempts=0)
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v35','--valley-sections',str(out),'--source-bank',str(bankdir),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
