"""Extend inspector17 for explicitly conditional local group-fit review.
REUSE CHECK: same six approved GIS/imagery sources, fixed anchors, physical
area sampler, render transfer and supported band metrics. No new renderer.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'_scratch/earth_source_inspection_20261031_v17.py').read_text(encoding='utf-8')
a=s.index('def inspect_fine_pilot_review():');b=s.index("if '--fine-pilot-review' in sys.argv:",a);fun=s[a:b]
fun=fun.replace('def inspect_fine_pilot_review():','def inspect_local_group_review():')
start=fun.index('    ap=argparse.ArgumentParser()');end=fun.index('    eligibility=',start)
fun=fun[:start]+'''    from types import SimpleNamespace
    ap=argparse.ArgumentParser();ap.add_argument('--local-group-review',required=True);ap.add_argument('--profile',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    a.phase='local method';a.diagnostic_terminal_failure=False
    cfg=json.loads(Path(a.profile).read_text(encoding='utf-8'));out=Path(a.out);out.mkdir();ev=Path(cfg['evidence_root']);method=Path(a.local_group_review)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt= json.loads((method/'READBACK.json').read_text(encoding='utf-8'));terrain=method/'windows.npz'
    assert sha(terrain)==receipt['payload_sha256']
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
    with np.load(cfg['guard']) as d:free=d['allowed']
    q=json.loads(Path(cfg['qualification']).read_text(encoding='utf-8'));geom=G.sheet_geom('lp',frame=q['frame']);z=base;h,w=z.shape
    saved=np.load(terrain);checks=dict(full_forest_feasibility=receipt['forest'],scope='Conditional local fits; boundaries fixed from global feasibility witness, not author-approved terrain. No full pilot or all-domain raw-routing acceptance.',local_windows=[dict(held_exact=r['held_exact'],no_interior_raw_terminals=r['no_interior_raw_terminals']) for r in receipt['windows']])
''' +fun[end:]
fun=fun.replace("'LP 75 m rolling-plains pilot | '+a.phase.upper()+' | six approved GIS references'", "'75 m source-relief repair | CONDITIONAL LOCAL TEST | six approved GIS references'")
fun=fun.replace("'Whole retained frame; north up.'", "'Locator: original bed, not a new pilot.'").replace("'Final morphology and novelty need visual review.'", "'Global pilot and final routing checks still pending.'")
needle='    comparisons=[];arrays={};bands='
fun=fun.replace(needle,"    draw.text((560,420),'Boundary heights: feasibility witness; these are local tests.',font=small,fill='#a06000')\n    draw.text((560,455),'Review: does the intermediate preserve branching and variety?',font=small,fill='black')\n"+needle)
fun=fun.replace("sy=y-42;sx=x-42;local=z[sy:y+43,sx:x+43];support=free[sy:y+43,sx:x+43];assert np.isfinite(local).all()", "local=saved[f'window_{i}_fitted'][8:93,8:93];support=saved[f'window_{i}_free'][8:93,8:93];assert np.isfinite(local).all()")
fun=fun.replace("' | Earth GIS / '+a.phase+' Cëaroi / scientific imagery'", "' | Earth GIS / conditional fitted field / scientific imagery'")
fun=fun.replace("status=('DIAGNOSTIC_RED_DRAINAGE_NOT_ACCEPTANCE' if a.diagnostic_terminal_failure else 'MATCHED_FINE_COMPARISON_PENDING_VISUAL_REVIEW')", "status='CONDITIONAL_LOCAL_METHOD_PENDING_VISUAL_REVIEW_NOT_PILOT'")
fun=fun.replace("    print(json.dumps(dict(status=receipt['status'],phase=a.phase,checks=checks)),flush=True)","    saved.close()\n    print(json.dumps(dict(status=receipt['status'],phase=a.phase,checks=checks)),flush=True)")
fun=fun.replace("anchors=json.loads((ev/'feature_placement_support_20261031_r2/READBACK.json').read_text())['separated_raw_junction_anchors']","anchors=[dict(yx=r['anchor_yx']) for r in receipt['windows']]")
s=s[:a]+fun+"if '--local-group-review' in sys.argv:\n    inspect_local_group_review()\n    raise SystemExit(0)\n\n"+s[a:]
ast.parse(s);dest=p/'_scratch/earth_source_inspection_20261031_v18.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
print(dest.name)
