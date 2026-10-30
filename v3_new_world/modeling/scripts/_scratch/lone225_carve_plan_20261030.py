"""Qualify the installed opt-in carving plan against the preserved full source.
REUSE CHECK: installed v63 plan-only, v62 null replay, full readback and durable
publisher supply planning/proofs/copy semantics. No replacement terrain path.
"""
import hashlib,json,os,sys,time,contextlib
from pathlib import Path
import l3_mountain_lem_v63 as D
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
start=time.perf_counter();saved=rf/'mountain_lem_20261029_bed_review_v62_lp'
null=read(ev/'lone225_v63_null_20261030.json');assert null['status']=='READ_ONLY_BASELINE_BIT_EXACT' and null['driver_sha256']==sha(Path(D.__file__))
plan=rf/'_work_lone225_v63_plan_20261030/lp_tile_plan.json'
argv=read(saved/'PROVENANCE.json')['run']['command'].copy()
for flag,value in [('--out',rf/'lone225_v63_plan_20261030'),('--work',plan.parent),('--tag','lone_carve_plan_20261030')]:argv[argv.index(flag)+1]=str(value)
argv+=['--lone-carve','225:7:1.35:1.25','--plan-only','--tile-plan',str(plan)]
sys.argv=argv
with (ev/'lone225_v63_plan_20261030.stdout.log').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log):D.main()
old=read(rf/'_work_mountain_lem_20261029_lp_bed_plan_v62/lp_tile_plan.json')['tiles'];new=read(plan)['tiles'];prior=read(ev/'lone225_dependency_plan_20261030_r3.json')
assert len(old)==len(new)==153
changed=[]
for a,b in zip(old,new):
    assert all(a[k]==b[k] for k in ('tile','bbox','sig','own_px','dep_px'))
    if a['h_dep']!=b['h_dep']:changed.append(a['tile'])
assert changed==prior['changed_tiles']==[24,107]
for row in prior['details']:assert new[row['tile']]['h_dep']==row['new_h_dep']
result=dict(passed=True,driver_sha256=sha(Path(D.__file__)),plan_sha256=sha(plan),changed_tiles=changed,unchanged_tiles=151,
    null_receipt_sha256=sha(ev/'lone225_v63_null_20261030.json'),seconds=time.perf_counter()-start,command=argv,terrain_written=False)
with (ev/'lone225_v63_plan_qualification_20261030.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
