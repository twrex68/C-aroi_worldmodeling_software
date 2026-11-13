"""Pack exact approved controls into the existing carver input schema."""
from pathlib import Path
import argparse,hashlib,json,traceback
import numpy as np
from world_model.district_carver import REAL_CODE_PATHS,validate_real_authority,validate_real_arrays,condition_targets
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def item(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
try:
    request_path=B/'full_run_plan_checkpoint_20261112/REQUEST.json';request=read(request_path)
    approval_path=B/'inland_50m_approval_20261112/APPROVAL.json';approval=read(approval_path)
    assert approval['execution_authorized'] and approval['request']==item(request_path)
    interface_path=R/request['profile']['path'];assert sha(interface_path)==request['profile']['sha256'];interface=read(interface_path)
    support=R/interface['inputs']['support']['path'];assert sha(support)==interface['inputs']['support']['sha256']
    controls=R/request['controls']['path'];assert sha(controls)==request['controls']['sha256']
    with np.load(support,allow_pickle=False) as f:z=f['baseline_m']
    with np.load(controls,allow_pickle=False) as f:arrays={key:f[key] for key in ('authored_fixed','context_fixed','outlets')}
    arrays['height_m']=z;terrain=a.out/'CONTROLS.npz';np.savez(terrain,**arrays)
    p=dict(schema='district-carver-real-unit-v1',generation_id='lp-e024-inland-50m-20261112-r1',world_id='cearoi',
        inputs=dict(terrain=item(terrain),measurements=request['scalar_measurements'],verification=request['measurement_verification']),
        code={rel:sha(R/rel) for rel in REAL_CODE_PATHS},spacing_m=50.,height_datum='retained Cearoi model metres; exact accepted anchor',
        metric_frame=request['metric_frame'],control_role='qualified_real_unit_controls',required_connections=[],
        authority=dict(request=item(request_path),approval=item(approval_path)),**request['recipe'])
    q,iface,scope=validate_real_authority(p,R);validate_real_arrays(arrays,R,q,iface)
    targets,mixture=condition_targets(read(R/p['inputs']['measurements']['path']),p['seed'])
    assert p['connectivity']['max_cut_m']==2*targets['relief_1km_mw_m']
    with np.load(terrain,allow_pickle=False) as f:
        for key,value in arrays.items():assert np.array_equal(f[key],value)
    (a.out/'PROFILE.json').write_text(json.dumps(p,indent=2)+'\n',encoding='utf-8')
    (a.out/'PREPARE.json').write_text(json.dumps(dict(passed=True,source_baseline_exact=True,registered_masks_exact=True,
        cells=z.size,anchor_m=float(z[tuple(interface['anchor_yx'])]),profile=item(a.out/'PROFILE.json'),
        targets=targets,execution_scope=scope,terrain_generated=False,layouts=0),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
