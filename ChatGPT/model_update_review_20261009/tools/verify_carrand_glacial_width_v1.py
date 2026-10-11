import ast
from types import SimpleNamespace
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from verify_carrand_glacial_v11 import api
PROFILE=PKG/'profiles/carrand_glacial_width_v1.json'
def worker(report):
 p=load_json(PROFILE)
 for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
 path=ROOT/p['inputs']['candidate']['path'];tree=ast.parse(path.read_text(encoding='utf-8'));nodes=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Assign) and ast.unparse(n).startswith('w_dense = np.interp'):nodes.append(n)
  if isinstance(n,ast.If) and ast.unparse(n.test)=='a.control_width_convention == \'full_width\'':nodes.append(n)
 assert len(nodes)==2
 code=compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec');values={}
 for mode in ['legacy_radius','full_width']:
  e=dict(np=np,cf=np.array([0,.25,.5,.75,1.]),st_frac=np.array([0,.5,1.]),st_w=np.array([1.,8.,15.]),order=np.arange(3),wmax_frac=1.,a=SimpleNamespace(control_width_convention=mode));exec(code,e);values[mode]=e['w_dense']
 checks=dict(legacy_radius_unchanged=np.array_equal(values['legacy_radius'],np.array([1.,4.5,8.,11.5,15.])),physical_full_width_exact=np.array_equal(2*values['full_width'],values['legacy_radius']))
 # Actual transverse profile: a 10 km full-width control must end at +/-5 km.
 h=w=121;tr=np.zeros((h,w),bool);tr[60,60]=True;zD=np.full((h,w),100.);fl=np.where(tr,-20.,np.nan);wd=np.where(tr,5.,0.)
 e=dict(np=np,ndimage=ndimage,H=h,W=w,zD=zD,sculpt=np.ones((h,w),bool),gyy_l=np.full((h,w),.1),gxx_l=np.full((h,w),.1),FF=.3);exec(api(path)[0],e);z=e['_v7_profile'](tr,fl,wd);idx=np.flatnonzero(z[60]<100.)
 checks['actual_profile_inside_full_width']=bool(np.array_equal(idx,np.arange(11,110)))
 checks['banks_at_5km_unchanged']=bool(z[60,10]==100 and z[60,110]==100)
 checks['centre_floor_exact']=bool(z[60,60]==-20)
 write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},scope='Actual width conversion and U-profile for current physical full-width controls. Legacy default remains radius. No current geometry or original producer altered; local ring-release and full carving integration remain.'))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(__file__).with_name('verify_carrand_glacial_v11.py'),)))
