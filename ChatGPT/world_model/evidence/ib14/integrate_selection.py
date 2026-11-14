"""Byte-preserving opt-in integration after the independent pooling proof."""
from pathlib import Path
import json

D=Path(__file__).resolve().parent
R=D.parents[3]
proof=json.loads((D/'pooling_r1/out/VERIFY.json').read_text())
assert proof['passed']

def edit(rel, replacements):
    p=R/rel
    old=p.read_bytes()
    raw=old
    for a,b in replacements:
        a,b=a.encode(),b.encode()
        if b'\r\n' in old:
            a=a.replace(b'\n',b'\r\n');b=b.replace(b'\n',b'\r\n')
        assert raw.count(a)==1,(rel,a)
        raw=raw.replace(a,b)
    p.write_bytes(raw)
    print(rel,'CRLF',old.count(b'\r\n'),'->',raw.count(b'\r\n'))

helpers=(D/'pooling_prototype.py').read_text().split('@njit(cache=True)',1)[1]
helpers='@njit(cache=True)'+helpers
edit('ChatGPT/world_model/drainage_contracts.py',[
    ('def _validate_witness(',helpers+'\n\ndef _validate_witness('),
    ('                      cell_limit=262144):','                      cell_limit=262144, selection="root_first"):'),
    ('    z, locked, outlets = _inputs(origin, fixed, ports)\n    # A producer',
     '    _require(type(selection) is str and selection in ("root_first", "bounded_tree_l2"), "Unknown requested selection")\n    z, locked, outlets = _inputs(origin, fixed, ports)\n    # A producer'),
    ('    result = _select_witness(wish, lo, hi, receiver, order, drops)\n    edge = receiver >= 0',
     '''    selection_report = {}
    if selection == "bounded_tree_l2":
        continuous, merges = _least_squares_forest(wish, lo, hi, receiver, order, drops)
        rounded = np.minimum(np.maximum(continuous, lo), hi).astype(np.float32)
        result = _select_witness(rounded, lo, hi, receiver, order, drops)
        selection_report = dict(selection=selection,
            selection_objective='unweighted squared request error on the selected forest',
            selection_continuous_blocks_pooled=int(merges),
            selection_max_rounding_adjustment_m=float(np.max(abs(result.astype(float)-continuous))),
            selection_exact_float32_optimizer=False,
            selection_named_array_bytes_upper_bound=72*z.size+256)
    else:
        result = _select_witness(wish, lo, hi, receiver, order, drops)
    edge = receiver >= 0'''),
    ("        request_reference='float32 request with exact fixed controls', exact_optimizer=False)",
     "        request_reference='float32 request with exact fixed controls', exact_optimizer=False, **selection_report)"),
])
edit('ChatGPT/world_model/district_carver.py',[
    ('# Exact retained schema of requested-path construction.',
     '''L2_BOUNDED_CODE_PATHS = METRIC_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v141.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v145.py',
    'ChatGPT/world_model/drainage_contracts.py')
REAL_L2_BOUNDED_CODE_PATHS = L2_BOUNDED_CODE_PATHS + (
    'ChatGPT/world_model/district_descriptors_v5.py',)

# Exact retained schema of requested-path construction.'''),
    ("    bounded=(real_bounded or p.get('schema')=='district-carver-component-v3') and p.get('connectivity',{}).get('method')=='bounded_witness'",
     "    l2=p.get('connectivity',{}).get('method')=='bounded_l2_witness'\n    bounded=(real_bounded or p.get('schema')=='district-carver-component-v3') and p.get('connectivity',{}).get('method') in ('bounded_witness','bounded_l2_witness')"),
    ("'retained_precision_breach','bounded_witness'),'Explicit", "'retained_precision_breach','bounded_witness','bounded_l2_witness'),'Explicit"),
    ("require(p['connectivity']['method']!='bounded_witness' or bounded", "require(p['connectivity']['method'] not in ('bounded_witness','bounded_l2_witness') or bounded"),
    ("'retained_precision_breach','bounded_witness')\n    require(p['control_role']", "'retained_precision_breach','bounded_witness','bounded_l2_witness')\n    require(p['control_role']"),
    ('set(REAL_BOUNDED_CODE_PATHS if real_bounded else BOUNDED_CODE_PATHS if bounded',
     'set(REAL_L2_BOUNDED_CODE_PATHS if real_bounded and l2 else L2_BOUNDED_CODE_PATHS if bounded and l2 else REAL_BOUNDED_CODE_PATHS if real_bounded else BOUNDED_CODE_PATHS if bounded'),
    ('        if real_bounded:import l3_plains_stage_v144 as metric_plains',
     '        if bounded and l2:import l3_plains_stage_v145 as metric_plains\n        elif real_bounded:import l3_plains_stage_v144 as metric_plains'),
])
