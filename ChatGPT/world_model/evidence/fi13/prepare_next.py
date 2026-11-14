"""Freeze one proposed component comparison; do not construct terrain."""
import argparse,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
from world_model.district_carver import BOUNDED_CODE_PATHS,condition_targets
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/dcr12/prepare_r6/out/PROFILE.json'
profile=read(old)
for item in profile['inputs'].values():assert sha(a.root/item['path'])==item['sha256']
targets,_=condition_targets(read(a.root/profile['inputs']['measurements']['path']),profile['seed'])
old_report=a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/dcr12/candidate_r6/out/REPORT.json'
assert targets==read(old_report)['generation']['targets']
size=256;latitude=38.;radius=10512.07*1000.
dlat=math.degrees(50./radius)
profile.update(schema='district-carver-component-v3',generation_id='proposed-bounded-witness-component',
    metric_frame=dict(H=size,W=size,lat_n=latitude+size*.5*dlat,lon_w=0.,dlat_deg=dlat,
        dlon_deg=math.degrees(50./(radius*math.cos(math.radians(latitude))))),
    code={rel:sha(a.root/rel) for rel in BOUNDED_CODE_PATHS},
    connectivity=dict(method='bounded_witness',max_initial_adjustment_m=targets['relief_1km_mw_m'],
        max_cut_m=profile['connectivity']['max_cut_m'],minimum_grade=.005))
dest=a.out/'PROPOSED_PROFILE.json';dest.write_text(json.dumps(profile,indent=2)+'\n')
plan=dict(status='PROPOSED_NOT_APPROVED',new_terrain_attempts=1,new_review_layouts=1,
    requested_additional_seconds=0,requested_additional_output_bytes=0,
    reserved_existing_seconds=180,reserved_existing_output_bytes=100000000,
    profile=dict(path=dest.relative_to(a.root).as_posix(),sha256=sha(dest)),
    input_identities=profile['inputs'],seed=profile['seed'],main_cells=65536,
    physical_scope='Manufactured 256 by 256 component; nominal 50 m, Cëaroi sphere, numerical centre latitude 38 degrees. No geographic placement or new real-unit controls.',
    baseline_comparator=dict(path=old_report.relative_to(a.root).as_posix(),sha256=sha(old_report)),
    parameters=profile['connectivity'],
    work=[dict(seconds=15,task='Verify identities, registered physical spacing, baseline witness and measured memory; stop on mismatch.'),
          dict(seconds=60,task='One exact seeded component generation through the existing adapter; retain requested, accepted and interval stages. No automatic retry.'),
          dict(seconds=35,task='Independent saved-array custody, all-cell raw routing, cut/initial bounds, existing descriptors and directional-structure diagnostics. No invented morphology or novelty pass threshold.'),
          dict(seconds=60,task='One R117 review: prior v136 final, new initial/final, raw drainage, initial displacement and requested-cut correction. Common tint/light and disclosed 2x shading; physical scales, context and no invented locator. No replacement layout.'),
          dict(seconds=10,task='Inspect, retain failures, attest unchanged production/test inputs and reconcile resources.')],
    limits=dict(cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736),
    tests='Carry forward current local full-suite pass only while complete source/input identity check matches. Production edits require a fresh plan with the 300-second suite reservation.',
    exclusions=['No full-size Lishan/Palantine generation or hold release','No new data acquisition or bank admission','No claim of Earth-matched morphology, novelty or calibrated erosion from scalar/routing checks'],
    review_gate='Stop on failed drainage/custody/bounds; preserve one attempted terrain and any diagnostic review. Investigate visible witness-aligned valleys before a real-unit proposal.')
(a.out/'NEXT_ROUND_PLAN.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n')
