import argparse,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence';T=R/'ChatGPT/model_update_review_20261009'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['reference','interrupt','resume']);phase=ap.parse_args().phase
p=json.loads((P/'saral_driver_growth_v1.json').read_bytes().decode('utf-8'));p['phase']=phase
paths=dict(candidate_driver=T/'terrain_candidates_v2/l3_mountain_lem_v46_saral.py',state_adapter=T/'tools/saral_driver_growth_state_v1.py',recovery=T/'tools/saral_driver_recovery_v1.py',baseline=E/'saral_driver_growth_v1.work/SARAL_DRIVER_GROWTH_v1.json')
if phase=='resume':paths.update(interrupted_receipt=E/'saral_driver_interrupt_v1.json',interrupted_state=E/'saral_driver_interrupt_v1.work/growth/tile_0000_part.npz',reference=E/'saral_driver_reference_v1.work/SARAL_DRIVER_RECOVERY_v1.json')
for k,q in paths.items():p['inputs'][k]=dict(path=q.relative_to(R).as_posix(),sha256=hashlib.sha256(q.read_bytes()).hexdigest(),bytes=q.stat().st_size)
p['scope']='Actual driver resampling plus exact float64 convergence history and recovery; no terrain completion claim.'
with (P/f'saral_driver_{phase}_v1.json').open('x',encoding='utf-8') as f:json.dump(p,f,indent=2);f.write('\n')
