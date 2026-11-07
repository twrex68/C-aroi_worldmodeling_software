"""Same-line actual fitting-support view, extending inspector54/45.
REUSE CHECK: inspect_single_grid_support retains exact author-art registration,
physical aspect, legend, locator and saved mask rendering. No new renderer.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v54.py').read_text(encoding='utf-8')
a=old.index('def inspect_single_grid_support():');b=old.index("if '--single-grid-support' in sys.argv:",a)
body=old[a:b].replace('inspect_single_grid_support','inspect_fitting_support').replace('single-grid-support','production-fitting-support').replace('a.single_grid_support','a.production_fitting_support')
body=body.replace("r=read(src/'READBACK.json');n=Path(a.native_inventory);nr=read(n/'READBACK.json')", "proposal=src;pr=read(proposal/'READBACK.json');src=Path(pr['source_control']);r=read(src/'READBACK.json');n=Path(a.native_inventory);nr=read(n/'READBACK.json')\n    assert digest(proposal/'fitting_support.npz')==pr['payload_sha256']\n    with np.load(proposal/'fitting_support.npz') as data:\n        allowed=data['adaptation_allowed'];fixed=data['authored_fixed'];guard=data['numerical_read_stencil']\n    assert int(allowed.sum())==pr['adaptation_allowed_cells'] and not np.any(allowed&fixed)\n    assert fixed.sum()==1 and fixed[tuple(r['anchor_yx'])] and np.array_equal(allowed,~(guard|fixed))")
body=body.replace('Single 25 m production grid | proposed source/control field, NOT carved terrain','Actual Cëaroi fitting support | surrounding terrain open to natural adaptation')
body=body.replace('Blue: new read frame. Magenta: old pilot frame, retained only as evidence. Red: unchanged physical outlet anchor.','Blue: existing production frame. Magenta: old pilot evidence frame. Red: unchanged physical outlet anchor.')
body=body.replace('Retained source field: basin locator and read context','Proposed fitting area: full surrounding landscape')
body=body.replace('overview[locator]=[105,185,135]', "overview[allowed]=[235,171,70];overview[locator&allowed]=[105,185,135];overview[guard]=[190,70,90]")
body=body.replace('Green is a coarse-derived locator, NOT a frozen fitting edge.','Green + orange may adapt; green catchment outline is not fixed.')
body=body.replace("'The two-native-cell read margin is numerical context, not proven bank width.',", "f\"Adaptation permitted: {pr['adaptation_allowed_cells']:,} cells; no height changes in this proposal.\",")
body=body.replace("'No held/editable mask published; specific fitting remains open.',", "'Only the red outlet is geographically fixed here; boundary stencil is numerical read context.',")
body=body.replace("'Natural banks, outside continuation and actual target fit still need qualification.'", "'Actual banks, external drainage, detail, novelty and32GiB fitting remain gates before acceptance.'")
body=body.replace('Review: accept this geographic source/control field for continued bank and holistic-placement qualification?','Review: accept the green + orange surroundings as available for connected terrain placement and fitting?')
body=body.replace('This does not approve a terrain launch, smooth terrain, new erosion, final joins or a budget change.','This reviews support only; it does not approve unproven banks, drainage, final terrain or a budget change.')
body=body.replace("status='SINGLE_GRID_CONTROL_FIELD_REVIEW_PENDING'", "status='ACTUAL_TARGET_FITTING_SUPPORT_REVIEW_PENDING',fitting_support_sha256=pr['payload_sha256'],adaptation_allowed_cells=pr['adaptation_allowed_cells']")
body += "if '--production-fitting-support' in sys.argv:\n    inspect_fitting_support();raise SystemExit(0)\n\n"
new=old[:a]+body+old[a:];ast.parse(new)
dest=p/'_scratch/earth_source_inspection_20261031_v55.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
