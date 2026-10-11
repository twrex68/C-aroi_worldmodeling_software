"""Exercise actual glacial floor/profile/finalization statements on diagnostic beds."""
import ast
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/carrand_glacial_v11.json'
def api(path):
    t=ast.parse(path.read_text(encoding='utf-8'));main=next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    prof=next(n for n in main.body if isinstance(n,ast.FunctionDef) and n.name=='_v7_profile')
    clamp=next(n for n in ast.walk(main) if isinstance(n,ast.Assign) and ast.unparse(n).startswith('floor_ctrl = np.where(ctrl_trunk & (floor_ctrl < 1.0)'))
    i=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Assign) and ast.unparse(n)=='z = zb')
    j=next(j for j,n in enumerate(main.body) if isinstance(n,ast.Assign) and ast.unparse(n).startswith('z32 ='))
    return tuple(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec') for nodes in ([prof],[clamp],main.body[i:j+1]))
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    old=api(ROOT/p['inputs']['legacy']['path']);new=api(ROOT/p['inputs']['candidate']['path'])
    h,w=32,42;yy,xx=np.mgrid[:h,:w];zD=(180+2*yy+3*xx+.1*yy*xx).astype(float)
    sculpt=np.zeros((h,w),bool);sculpt[4:28,3:24]=True;extra=np.zeros_like(sculpt);extra[9:23,20:39]=True
    prot=np.zeros_like(sculpt);prot[11,29]=True;lone=np.zeros_like(sculpt);lone[21,30]=True
    domain=(sculpt|extra)&~prot&~lone;trunk=np.zeros_like(sculpt);trunk[16,32:37]=True
    receive=trunk.copy();receive[16,32]=False
    floor=np.where(trunk,-40-xx,np.nan);width=np.where(trunk,5.,0.)
    def env(on):return dict(np=np,ndimage=ndimage,H=h,W=w,zD=zD,sculpt=sculpt,sculpt_ctrl=domain,prot=prot,lone_top=lone,gyy_l=np.ones((h,w)),gxx_l=np.ones((h,w)),FF=.3,ctrl_trunk=trunk,receiving_px=receive,floor_ctrl=floor.copy(),a=SimpleNamespace(receiving_bed_contract=on),receiving_only=None,receiving_affected=np.zeros_like(sculpt))
    eo,off,on=env(False),env(False),env(True)
    for code,e in [(old,eo),(new,off),(new,on)]:exec(code[0],e);exec(code[1],e)
    checks=dict(no_flag_floor_exact=np.array_equal(eo['floor_ctrl'],off['floor_ctrl'],equal_nan=True),receiving_submerged_floor_retained=np.array_equal(on['floor_ctrl'][receive],floor[receive]),nonreceiving_legacy_floor_retained=np.array_equal(on['floor_ctrl'][trunk&~receive],eo['floor_ctrl'][trunk&~receive]))
    zo=eo['_v7_profile'](trunk,eo['floor_ctrl'],width);zf=off['_v7_profile'](trunk,off['floor_ctrl'],width)
    checks['no_flag_profile_bit_exact']=np.array_equal(zo,zf)
    active=on['_v7_profile'](trunk,on['floor_ctrl'],width,domain)
    recv=on['_v7_profile'](trunk&receive,on['floor_ctrl'],width,domain);affected=(recv<zD)&domain
    checks['admitted_shore_fringe_profiled']=bool(np.any((active<zD)&~sculpt&domain&~trunk))
    checks['protected_and_lone_cells_unchanged']=np.array_equal(active[prot|lone],zD[prot|lone])
    checks['profile_only_lowers']=bool(np.all(active<=zD))
    # Simulate the inherited basin-fill operator overwriting the receiving bed.
    refilled=active.copy();refilled[affected]=zD[affected]
    on.update(zb=refilled,receiving_only=recv,receiving_affected=affected);exec(new[2],on)
    checks['receiving_bed_not_filled']=bool(np.all(on['z32'][affected]<=recv[affected].astype(np.float32)))
    checks['admitted_domain_not_restored']=bool(np.any((on['z32']<zD.astype(np.float32))&~sculpt&domain))
    checks['outside_union_domain_exact']=np.array_equal(on['z32'][~domain],zD.astype(np.float32)[~domain])
    for e,code in [(eo,old),(off,new)]:e.update(zb=zo.copy());exec(code[2],e)
    checks['no_flag_finalization_bit_exact']=np.array_equal(eo['z32'],off['z32'])
    checks['active_only_lowering_after_fill']=bool(np.all(on['z32']<=zD.astype(np.float32)))
    checks={k:bool(v) for k,v in checks.items()}
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=dict(receiving_trunk_cells=int(receive.sum()),receiving_profile_cells=int(affected.sum()),extra_domain_profile_cells=int(((active<zD)&~sculpt&domain).sum()),minimum_retained_bed_m=float(on['z32'].min())),scope='Actual source statements/functions with flag-off bit-exact comparison and explicit submerged receiving profiles. Diagnostic geometry, not the 148 real links or a full glacial execution; native routing/ice and current final wet-bed reader remain separate.'))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
