"""Bind qualified selective carving to copied checkpoints and the existing runner.
REUSE CHECK: full readback tile hashes, v63 plan qualification, durable publisher,
v36 signature checks and v7 contract are extended; no terrain solver/launcher.
"""
import contextlib,hashlib,io,json,os,shutil,time,sys,traceback
from pathlib import Path
import l3_mountain_lem_v63 as D
import c1_s12_medium_chain_v36 as R
root=Path(__file__).resolve().parents[4];scripts=Path(D.__file__).parent;rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def failed(kind,value,tb):
    with (ev/'lone225_v63_binding_20261030.failure.json').open('x',encoding='utf-8') as f:json.dump(dict(passed=False,error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2)
sys.excepthook=failed
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(p,value):
    with p.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
start=time.perf_counter();tag='20261030_lone225_carve_v63'
baseline=rf/'_work_mountain_lem_20261029_lp_bed_plan_v62/lp_tile_plan.json';candidate=rf/'_work_lone225_v63_plan_20261030/lp_tile_plan.json'
qualified=ev/'lone225_v63_plan_qualification_20261030.json';q=read(qualified);assert q['passed'] and q['plan_sha256']==sha(candidate)
auditpath=ev/'lp_bed_review_v62_full_readback.json';audit=read(auditpath);assert audit['passed'] and len(audit['tile_checks'])==153
src=rf/'_work_mountain_lem_20261029_bed_review_v62_lp';work=rf/f'_work_mountain_lem_{tag}_lp';out=rf/f'mountain_lem_{tag}_lp'
assert not work.exists() and not out.exists();work.mkdir()
checks={}
for row in audit['tile_checks']:
    if row['tile'] in q['changed_tiles']:continue
    name=f"tile_{row['tile']:04d}.npz";assert sha(src/name)==row['sha256']
    with (src/name).open('rb') as source:D._publish_durable_v50(work/name,lambda stream:shutil.copyfileobj(source,stream))
    assert sha(work/name)==row['sha256'];checks[name]=row['sha256']
assert len(checks)==151
artifacts=[baseline,candidate,qualified,auditpath,ev/'lone225_v63_null_20261030.json',ev/'lone225_dependency_plan_20261030_r3.json',Path(D.__file__)]
cfg=dict(schema='stage-d-carving-review-binding-v1',slug='lp',carve_specs=['225:7:1.35:1.25'],changed_tiles=[24,107],
    baseline_plan=baseline.relative_to(root).as_posix(),candidate_plan=candidate.relative_to(root).as_posix(),work=work.relative_to(root).as_posix(),
    checkpoints=checks,artifacts={p.relative_to(root).as_posix():sha(p) for p in artifacts},terrain_accepted=False)
binding=root/'ChatGPT/world_model/profiles/lp_lone225_carve_review_20261030.json';write(binding,cfg)
contract=read(scripts/'s13_stage_d_input_contract_v7.json');contract['schema']='cearoi_s13_stage_d_input_contract_v8'
contract['authority']='R151; approved 30 October selective carving review, including the overlapping dependency tile; final terrain held'
contract['audited_selector_sha256'][Path(D.__file__).name]=sha(Path(D.__file__))
contract['held_branches'].remove('--tile-plan-ref');contract['required_review_flags'].append('--lone-carve')
contract['carving_review']=dict(path=binding.relative_to(root).as_posix(),sha256=sha(binding))
contract['checkpoint_policy']='151 exact copies bound to source readback and unchanged dependency hashes; only approved changed tiles recompute; no signature waiver'
write(scripts/'s13_stage_d_input_contract_v8.json',contract)
assert R._carve_review_inputs(str(binding),'lp',work)==cfg
old=read(ev/'lp_bed_review_v62_launch_check.json')['runner_argv'];argv=old.copy();argv[1]=str(scripts/'c1_s12_medium_chain_v36.py');argv[3]=tag
argv+=['--lone-carve-review',str(binding),'--dry']
sys.argv=argv[1:]
commands=[]
def trace(frame,event,arg):
    if frame.f_code.co_filename==R.__file__ and frame.f_code.co_name=='step' and event=='call' and frame.f_locals['name']=='stageD':commands.append(frame.f_locals['cmd'].copy())
    return None
with contextlib.redirect_stdout(io.StringIO()) as captured:
    sys.settrace(trace)
    try:R.main()
    finally:sys.settrace(None)
assert len(commands)==1;command=commands[0]
field=Path(command[command.index('--field')+1]);inputs,code=R._stage_d_signatures('lp',R.ARGS['lp']['partition'],command,[str(field)])
rejected=[]
for flag,value in [('--lone-carve','225:7:1.35:2'),('--tile-plan-ref',str(candidate))]:
    bad=command.copy();bad[bad.index(flag)+1]=value
    try:R._stage_d_signatures('lp',R.ARGS['lp']['partition'],bad,[str(field)])
    except SystemExit:rejected.append(flag)
    else:raise AssertionError('Invalid command admitted')
original_hash=R.PV.sha256;sample=work/next(iter(checks))
try:
    R.PV.sha256=lambda p: '0'*64 if Path(p)==sample else original_hash(p)
    try:R._carve_review_inputs(str(binding),'lp',work)
    except SystemExit:rejected.append('checkpoint tamper')
    else:raise AssertionError('Tampered checkpoint admitted')
finally:R.PV.sha256=original_hash
import c1_s12_medium_chain_v35 as parent
for args in [['lp','null','unused','--dry'],['ela_tarem','null','unused','--dry'],old[1:]+['--dry']]:
    outputs=[]
    for module in (parent,R):
        sys.argv=['runner',*args] if args[0] in ('lp','ela_tarem') else args.copy()
        with contextlib.redirect_stdout(io.StringIO()) as output:module.main()
        outputs.append(output.getvalue())
    assert outputs[0]==outputs[1]
plan_line=next(s for s in captured.getvalue().splitlines() if s.startswith('== PLAN stageD:'))
write(ev/'lone225_v63_binding_20261030.json',dict(passed=True,seconds=time.perf_counter()-start,binding_sha256=sha(binding),
    contract_sha256=sha(scripts/'s13_stage_d_input_contract_v8.json'),runner_sha256=sha(Path(R.__file__)),copied_checkpoints=151,
    copied_bytes=sum(p.stat().st_size for p in work.iterdir()),dry_plan=plan_line,runner_argv=argv,work=str(work),output=str(out),
    driver_command=command,inputs=inputs,code=code,default_plans_exact=3,negative_checks=rejected))
