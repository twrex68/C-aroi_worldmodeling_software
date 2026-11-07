"""Extend inspector31 with receiving-alignment comparison; reuse RD2/scale.
REUSE CHECK: inspector31's six-source and full-context plate. References and
context read by link, not duplicated. Prior entry points remain AST exact.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch'
s=(p/'earth_source_inspection_20261031_v31.py').read_text(encoding='utf-8')
start=s.index('def inspect_holistic_seed():');end=s.index("if '--holistic-seed' in sys.argv:",start)
f=s[start:end].replace('def inspect_holistic_seed():','def inspect_receiving_alignment():')
f=f.replace("ap.add_argument('--holistic-seed',required=True)","ap.add_argument('--receiving-alignment',required=True);ap.add_argument('--alignment-check',required=True)")
f=f.replace("src=Path(a.holistic_seed);out=Path(a.out);out.mkdir()", "aligned=Path(a.receiving_alignment);out=Path(a.out);out.mkdir()")
f=f.replace("r=read(src/'READBACK.json');ctx=read(src/'CONTEXT.json')", "ar=read(aligned/'READBACK.json');src=Path(ar['source_directory']);r=read(src/'READBACK.json');ctx=read(src/'CONTEXT.json')\n    qr=read(Path(a.alignment_check)/'READBACK.json')\n    assert qr['payload_sha256']==ar['payload_sha256']")
needle="with np.load(src/'seed.npz') as d:z=d['seed_m'];analysis=d['analysis'];mutable=d['mutable']"
f=f.replace(needle,needle+"\n    assert sha(aligned/'alignment.npz')==ar['payload_sha256']\n    with np.load(aligned/'alignment.npz') as d:z=d['aligned_m']")
f=f.replace('Connected-landscape GIS seed at 25 m | BEFORE carving; no drainage or final-terrain acceptance','Receiving-profile adjustment at 25 m | Placement only; drainage remains BLOCKED')
f=f.replace('six sampled Earth inputs beside their placed terrain','Earth (left) beside aligned terrain (right)')
f=f.replace('red = numerical boundary. All interior terrain may evolve.','red = changed numerical boundary; no final regional join.')
f=f.replace("arr=d[ident+'_'+key];rgb=", "sl=np.s_[p0['bbox_yxyx'][0]:p0['bbox_yxyx'][1],p0['bbox_yxyx'][2]:p0['bbox_yxyx'][3]]\n          arr=d[ident+'_source'] if key=='source' else z[sl];rgb=")
f=f.replace("row=next(x for x in r['comparisons']", "row=next(x for x in qr['comparisons']")
f=f.replace("'5 km | 7,581,136 retained cells; numerical outer ring is 50 m wide.'", "f'5 km | Added grade {ar[\"added_grade_m_per_m\"]*1000:.2f} m/km; no clipping or smoothing.'")
f=f.replace("'Old generated demo cores are not height locks.'", "f'Analysis rise {ar[\"correction_analysis_m_percentiles\"][0]:.1f}-{ar[\"correction_analysis_m_percentiles\"][-1]:.1f} m; curvature retained.'")
f=f.replace("'Native upstream context checked; fine process'", "f'Anchor unchanged at {ar[\"anchor_height_m\"]:.3f} m;'")
f=f.replace('routing and final novelty are still unproven.','internal blockages and boundary fit unresolved.')
f=f.replace("'Question: does this initial landscape retain the connected landforms'", "'Question: does this regional adjustment retain the reference landforms'")
f=f.replace("'and variety needed to proceed to the bounded carving step?'", "'and variety while drainage preparation continues?'")
f=f.replace("status='HOLISTIC_SEED_VISUAL_REVIEW_NOT_TERRAIN_ACCEPTANCE'", "status='RECEIVING_ALIGNMENT_REVIEW_NOT_DRAINAGE_ACCEPTANCE'")
f=f.replace("seed_sha256=r['seed_sha256']", "seed_sha256=r['seed_sha256'],alignment_sha256=ar['payload_sha256']")
t=s.replace('def inspect_support_constraints():',f+"\nif '--receiving-alignment' in sys.argv:\n    inspect_receiving_alignment();raise SystemExit(0)\n\ndef inspect_support_constraints():")
before={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
(p/'earth_source_inspection_20261031_v32.py').write_text(t,encoding='utf-8',newline='\n')
print('Inspector32 alignment view added; inherited entry points unchanged')
