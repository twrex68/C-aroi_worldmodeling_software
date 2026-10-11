"""Prepare an explicitly selected phase of immutable real-driver verification."""
import argparse,json,hashlib,ast
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence';T=R/'ChatGPT/model_update_review_20261009'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('reference','interrupt','resume'));phase=ap.parse_args().phase
p=json.loads((P/'saral_driver_reference_v1.json').read_text(encoding='utf-8'));p['phase']=phase
paths=dict(candidate_driver=T/'terrain_candidates_v2/l3_mountain_lem_v47_saral.py',state_adapter=T/'tools/saral_driver_growth_state_v2.py',recovery=T/'tools/saral_immutable_growth_proof_v1.py',measured_actual_core=E/'saral_driver_reference_v1.json')
if phase=='resume':paths.update(interrupted_receipt=E/'saral_immutable_interrupt_v1.json',reference=E/'saral_immutable_reference_v1.work/SARAL_IMMUTABLE_DRIVER_v1.json')
for key,path in paths.items():
    if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8'))
    p['inputs'][key]=dict(path=path.relative_to(R).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
p['scope']='Retain all actual driver growth checkpoints using the tested immutable journal; no new terrain shape or growth operator.'
with (P/f'saral_immutable_{phase}_v1.json').open('x',encoding='utf-8') as f:json.dump(p,f,indent=2);f.write('\n')
source=f'''from pathlib import Path
from carrand_bounded_job_v1 import PKG,run
from saral_immutable_growth_proof_v1 import worker
PROFILE=PKG/'profiles/saral_immutable_{phase}_v1.json'
def wrapped(report):return worker(report,PROFILE)
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,wrapped,extra_sources=tuple(Path(__file__).with_name(n) for n in ['saral_immutable_growth_proof_v1.py','saral_driver_growth_state_v2.py','saral_driver_controls_v1.py','verify_saral_driver_controls_v1.py'])))
'''
with (T/f'tools/run_saral_immutable_{phase}_v1.py').open('x',encoding='utf-8') as f:f.write(source)
print('Prepared immutable growth '+phase)
