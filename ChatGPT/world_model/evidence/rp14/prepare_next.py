"""Freeze the next requested-path component profile without generating it."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
from world_model.district_carver import BOUNDED_CODE_PATHS
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=a.root/'ChatGPT/world_model/evidence/br14/registration_r1/out/PROFILE.json'
profile=read(old)
for item in profile['inputs'].values():assert sha(a.root/item['path'])==item['sha256']
profile.update(generation_id='proposed-requested-path-component',code={rel:sha(a.root/rel) for rel in BOUNDED_CODE_PATHS})
assert {k:v for k,v in profile.items() if k not in ('code','generation_id')}=={k:v for k,v in read(old).items() if k not in ('code','generation_id')}
dest=a.out/'PROPOSED_PROFILE.json';dest.write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
plan=dict(status='PROPOSED_NOT_APPROVED',new_terrain_attempts=1,new_review_layouts=1,
    requested_additional_seconds=0,requested_additional_output_bytes=0,reserved_existing_seconds=90,reserved_existing_output_bytes=100000000,
    profile=dict(path=dest.relative_to(a.root).as_posix(),sha256=sha(dest)),
    prior_profile=dict(path=old.relative_to(a.root).as_posix(),sha256=sha(old)),
    retained_comparator='ChatGPT/world_model/evidence/br14/candidate_r1/out',
    main_cells=65536,seed=profile['seed'],parameters=profile['connectivity'],
    unchanged=['input data','fixed controls','ports','metric frame','seed','scalar targets','height/cut budgets'],
    work=[dict(seconds=10,task='Check all identities, physical chart and memory before constructor.'),
          dict(seconds=30,task='One saved candidate through existing adapter, no automatic retry.'),
          dict(seconds=30,task='Independent saved-array custody, routing, local bounds, same-request comparison and descriptors.'),
          dict(seconds=10,task='One R117 layout with matching scales/tint/light and full context, no replacement.'),
          dict(seconds=10,task='Inspect morphology, verify unchanged full-suite applicability and close accounting.')],
    limits=dict(cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736),
    review_question='Does the new path selection remove the stepped horizontal valleys while preserving appropriate district structure?',
    gates=['No full-size execution or hold release','No acquisition or source/bank admission','Stop on drainage/control/bound failure',
           'No invented morphology/novelty threshold','Current complete local tests apply only while input identities and file set match'],
    cost_basis='Prior 65,536-cell attempt 6.08 s, verification 6.59 s, render 1.22 s; current 15,851-cell independent v143 check 6.19 s including compilation and exhaustive verification. The 30 s candidate/verification allocations allow the larger path-search population.')
(a.out/'NEXT_ROUND_PLAN.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
