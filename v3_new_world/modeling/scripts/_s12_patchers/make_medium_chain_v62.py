"""v62: the chain owns an opt-in identity-gated route to the typed slice.
REUSE CHECK: v61 owns the held chain and the bound v127 declaration; the
_fine_plains_review branch is the template for an exempted, identity-checked
single-stage invocation. v62 adds --receiving-join-slice: the chain verifies
the manifest's plains_fit pin (schema, authorization false, candidate name
equals this runner's declaration, producer file sha equals the manifest code
pin) and then invokes the producer's own --receiving-join-profile route,
whose profile-pinned inputs, atomic readback and regression identity carry
the run's provenance (the receiving-join owner-receipt convention). The
EARTH_WORKFLOW_HOLD still fires on every other invocation; no selection,
guard or hold changes. Chain invocation is execution plumbing, never bank
admission, qualification, acceptance or launch authority.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'c1_s12_medium_chain_v61.py').read_text(encoding='utf-8')
def replace(a,b):
 global text
 assert text.count(a)==1,a
 text=text.replace(a,b)
text=old
replace('"""c1_s12_medium_chain_v61.py - the plains_fit binding adopts the typed slice producer.',
 '"""c1_s12_medium_chain_v62.py - the chain owns an opt-in route to the typed slice.\nREUSE CHECK: v61 unchanged except one new exempted branch, --receiving-join-slice,\nwhich verifies the manifest\'s plains_fit pin (candidate name equals this runner\'s\ndeclaration; producer sha equals the manifest code pin) and invokes the producer\'s\nown --receiving-join-profile route. Every other invocation still hits the\nEARTH_WORKFLOW_HOLD. See _s12_patchers/make_medium_chain_v62.py.\n\nc1_s12_medium_chain_v61.py - the plains_fit binding adopts the typed slice producer.')
replace('if __name__ == "__main__" and "--compare-saved" not in sys.argv and "--fine-review" not in sys.argv:\n    _require_qualified_earth_workflow()',
 'if __name__ == "__main__" and "--compare-saved" not in sys.argv and "--fine-review" not in sys.argv and "--receiving-join-slice" not in sys.argv:\n    _require_qualified_earth_workflow()')
NEW='''def _receiving_join_slice():
    """Chain-owned invocation of the typed slice; identity-gated, no launch authority."""
    ap=argparse.ArgumentParser()
    ap.add_argument('--receiving-join-slice',required=True,help='typed receiving-join slice profile (JSON)')
    ap.add_argument('--out',required=True)
    ap.add_argument('--work',default=None)
    ap.add_argument('--resume',action='store_true')
    ap.add_argument('--production-bindings',default='ChatGPT/world_model/profiles/lp_production_manifest_v2.json')
    a=ap.parse_args()
    manifest=Path(a.production_bindings) if Path(a.production_bindings).is_absolute() else (PV.PROJECT/a.production_bindings)
    manifest=manifest.resolve()
    if not manifest.is_file() or not manifest.is_relative_to(PV.PROJECT):raise SystemExit('HOLD: production bindings manifest missing or outside the project')
    doc=json.loads(manifest.read_text(encoding='utf-8'))
    if doc.get('schema')!='terrain-production-readiness-v1' or doc.get('production_authorized') is not False:raise SystemExit('HOLD: production bindings manifest schema or authorization mismatch')
    declared=PRODUCTION_STAGE_DECLARATIONS['plains_fit']
    stage=next((s for s in doc.get('stages',[]) if s.get('id')=='plains_fit'),None)
    if stage is None or Path(stage['candidate_path']).name!=declared:raise SystemExit('HOLD: manifest plains_fit candidate differs from this runner declaration')
    pinned={row['path']:row['sha256'] for row in doc.get('code',[])}.get(stage['candidate_path'])
    producer=_producer_path(declared)
    if pinned is None or not producer.is_file() or PV.sha256(producer)!=pinned:raise SystemExit('HOLD: plains_fit producer identity differs from the manifest pin')
    profile=Path(a.receiving_join_slice).resolve()
    if not profile.is_file():raise SystemExit('STOPPED: slice profile missing: %s'%profile)
    command=[sys.executable,'-B',str(producer),'--receiving-join-profile',str(profile),'--root',str(PV.PROJECT),'--out',str(Path(a.out).resolve())]
    if a.work:command+=['--work',str(Path(a.work).resolve())]
    if a.resume:command+=['--resume']
    result=subprocess.run(command,cwd=HERE)
    if result.returncode:raise SystemExit('STOPPED: preserved slice failure or refusal (exit %d)'%result.returncode)
    print('Chain-invoked typed slice saved; input identity, saved readback and regression are enforced by the producer route. Not bank admission, drainage, morphology or terrain acceptance; no COMPLETE or downstream release.',flush=True)

if __name__ == "__main__":
    if "--compare-saved" in sys.argv:'''
replace('if __name__ == "__main__":\n    if "--compare-saved" in sys.argv:',NEW)
replace('    elif "--fine-review" in sys.argv: _fine_plains_review()\n    elif "--downstream-review" in sys.argv: _downstream_review()\n    else: main()',
 '    elif "--fine-review" in sys.argv: _fine_plains_review()\n    elif "--downstream-review" in sys.argv: _downstream_review()\n    elif "--receiving-join-slice" in sys.argv: _receiving_join_slice()\n    else: main()')
ast.parse(text)
fn=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
aa,bb=fn(old),fn(text)
assert all(v==bb[k] for k,v in aa.items()),'an existing function changed'
assert set(bb)-set(aa)=={'_receiving_join_slice'}
dest=p/'c1_s12_medium_chain_v62.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
