"""Verified selective-carving checkpoint reuse in the existing review runner.
REUSE CHECK: v35 owns contracts/tracking/owner/recovery; v63 owns dependency
hashes. Add a pinned review binding and verified copied-work admission only.
"""
import ast,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
def main():
    raw=(HERE/'c1_s12_medium_chain_v35.py').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='2ce37333fb6387a6677e6ea06be628204af79370d2f7b6cc2f648562edcbd322'
    parent=raw.decode('utf-8').replace('\r\n','\n');body=parent;edits=[]
    def once(old,new):
        nonlocal body
        assert body.count(old)==1,old[:90]
        body=body.replace(old,new,1);edits.append((old,new))
    once('"""c1_s12_medium_chain_v35.py','"""c1_s12_medium_chain_v36.py — verified selective carving review.\nREUSE CHECK: extend v35 owner/contracts with pinned copied-checkpoint admission.\nDefault commands and downstream holds remain intact.\n\nc1_s12_medium_chain_v35.py')
    anchor='def _review_owner_attempt(report_raw, out_dir, work_dir, command, limits, snapshot,\n                          recovery_evidence=None):'
    helper='''def _carve_review_inputs(raw, slug, work=None):
    contract = json.loads((HERE / 's13_stage_d_input_contract_v8.json').read_text(encoding='utf-8'))
    binding = contract['carving_review']
    path = (HERE / raw).resolve()
    if path != (PV.PROJECT / binding['path']).resolve() or PV.sha256(path) != binding['sha256']:
        raise SystemExit('HOLD: carving review binding differs')
    cfg = json.loads(path.read_text(encoding='utf-8'))
    if cfg.get('schema') != 'stage-d-carving-review-binding-v1' or cfg.get('slug') != slug or len(cfg['carve_specs']) != 1:
        raise SystemExit('HOLD: carving review schema/sheet/variant differs')
    for rel, digest in cfg['artifacts'].items():
        member = (PV.PROJECT / rel).resolve()
        if not member.is_relative_to(PV.PROJECT) or member.is_symlink() or not member.is_file() or PV.sha256(member) != digest:
            raise SystemExit('HOLD: carving qualification artifact changed: ' + rel)
    old = json.loads((PV.PROJECT / cfg['baseline_plan']).read_text(encoding='utf-8'))['tiles']
    new = json.loads((PV.PROJECT / cfg['candidate_plan']).read_text(encoding='utf-8'))['tiles']
    if len(old) != len(new) or [r['tile'] for r in old] != list(range(len(old))):
        raise SystemExit('HOLD: plan coverage differs')
    changed = [a['tile'] for a,b in zip(old,new) if any(a[k] != b[k] for k in ('tile','bbox','sig','h_dep'))]
    if changed != cfg['changed_tiles']:
        raise SystemExit('HOLD: changed tile scope differs')
    expected = {f"tile_{r['tile']:04d}.npz" for r in old if r['tile'] not in changed}
    if set(cfg['checkpoints']) != expected:
        raise SystemExit('HOLD: copied checkpoint inventory differs')
    if work is not None:
        if work != (PV.PROJECT / cfg['work']).resolve() or work.is_symlink() or not work.is_dir() or {p.name for p in work.iterdir()} != expected:
            raise SystemExit('HOLD: seeded work does not contain exactly the qualified checkpoints')
        for name,digest in cfg['checkpoints'].items():
            member = work / name
            if member.is_symlink() or not member.is_file() or PV.sha256(member) != digest:
                raise SystemExit('HOLD: copied checkpoint changed: ' + name)
    return cfg


'''
    once(anchor,helper+anchor.replace('recovery_evidence=None):','recovery_evidence=None, seeded_work=False):'))
    once('            if attempt == 1 and (work_dir.exists() or out_dir.exists()):','            if attempt == 1 and (out_dir.exists() or (work_dir.exists() and not seeded_work)):')
    once('            return stem, attempt == 2, remaining_wall','            return stem, attempt == 2 or seeded_work, remaining_wall')
    for prefix in ('    if cmd[0] not in (','    review_driver = cmd[0] in (','    budget_driver = cmd[0] in (','    native_driver = cmd[0] in ('):
        old=next(l for l in body.splitlines(True) if l.startswith(prefix) and 'l3_mountain_lem_v62.py' in l)
        once(old,old.replace('"l3_mountain_lem_v62.py")','"l3_mountain_lem_v62.py", "l3_mountain_lem_v63.py")'))
    once('    contract_path = HERE / ("s13_stage_d_input_contract_v7.json"',
         '    contract_path = HERE / ("s13_stage_d_input_contract_v8.json" if cmd[0] == "l3_mountain_lem_v63.py" else\n                            "s13_stage_d_input_contract_v7.json"')
    once('    if native_driver:\n        source_import = table.get("verified_native_import")',
'''    if cmd[0] == 'l3_mountain_lem_v63.py':
        binding = contract['carving_review']
        cfg = _carve_review_inputs(str(PV.PROJECT / binding['path']), slug)
        if _one_flag(cmd, '--lone-carve', True) != cfg['carve_specs'][0] or (HERE / _one_flag(cmd, '--tile-plan-ref', True)).resolve() != (PV.PROJECT / cfg['baseline_plan']).resolve():
            raise SystemExit('HOLD: carving command differs from qualified binding')
        add(PV.PROJECT / binding['path'])
        for rel in cfg['artifacts']: add(PV.PROJECT / rel)
    if native_driver:
        source_import = table.get("verified_native_import")''')
    once('    a = ap.parse_args()','    ap.add_argument("--lone-carve-review", default=None, help="pinned carving review and copied checkpoint binding")\n    a = ap.parse_args()\n    if a.lone_carve_review and not a.bed_completion_review:\n        raise SystemExit("HOLD: carving review requires verified bed-review branch")')
    once('            owner_report, resume_review, review_wall = _review_owner_attempt(',
'''            seeded_review = False
            if a.lone_carve_review:
                _carve_review_inputs(a.lone_carve_review, s, (HERE / _one_flag(cmd, '--work', True)).resolve())
                seeded_review = True
            owner_report, resume_review, review_wall = _review_owner_attempt(''')
    once('                full, limits, snapshot, a.native_review_recovery_evidence)',
         '                full, limits, snapshot, a.native_review_recovery_evidence, seeded_work=seeded_review)')
    once('    driver_name = ("l3_mountain_lem_v62.py" if a.bed_completion_review else',
         '    driver_name = ("l3_mountain_lem_v63.py" if a.lone_carve_review else\n                   "l3_mountain_lem_v62.py" if a.bed_completion_review else')
    once('    step("stageD", LEM,',
'''    if a.lone_carve_review:
        carve_cfg = _carve_review_inputs(a.lone_carve_review, s)
        d_args += ['--lone-carve', *carve_cfg['carve_specs'], '--tile-plan-ref', str(PV.PROJECT / carve_cfg['baseline_plan'])]
    step("stageD", LEM,''')
    ast.parse(body);reverse=body
    for old,new in reversed(edits):reverse=reverse.replace(new,old,1)
    assert reverse==parent
    target=HERE/'c1_s12_medium_chain_v36.py'
    if target.exists():assert target.read_text(encoding='utf-8')==body
    else:
        with target.open('x',encoding='utf-8',newline='\n') as f:f.write(body)
    print(target.name,hashlib.sha256(target.read_bytes()).hexdigest())
if __name__=='__main__':main()
