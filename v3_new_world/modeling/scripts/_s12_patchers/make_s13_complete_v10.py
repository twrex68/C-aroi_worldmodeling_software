"""Repair the existing Earth evidence contract; no terrain generation.
REUSE CHECK: s13_complete_v9 hashes unparsed inventory/use records and identifies
DEM examples by whole-container hash. The existing lifecycle check mocks files.
Extend that same gate, retaining before/after, morphology and command bindings.
Actual arrays and typed history are evidence, never visual acceptance by proxy.
"""
import ast
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
raw = (HERE / 's13_complete_v9.py').read_text(encoding='utf-8')
extra = r'''

def _earth_array(record, asset):
    """Verify a numeric member's content, separate from its enclosing file."""
    import numpy as np
    path = asset(record)
    if path.suffix.lower() == '.npz':
        member = record.get('member')
        if not isinstance(member, str) or not member:
            raise ValueError('EARTH REFERENCE HOLD: NPZ member required')
        with np.load(path, allow_pickle=False) as source:
            if member not in source.files:
                raise ValueError('EARTH REFERENCE HOLD: absent NPZ member')
            data = source[member]
    elif path.suffix.lower() == '.npy' and record.get('member') is None:
        data = np.load(path, allow_pickle=False)
    else:
        raise ValueError('EARTH REFERENCE HOLD: numeric NPY/NPZ evidence required')
    if data.ndim != 2 or not data.size or data.dtype.kind not in 'biuf' or not np.isfinite(data).all():
        raise ValueError('EARTH REFERENCE HOLD: invalid numeric evidence array')
    # Shape and dtype are part of the identity; a byte string alone is ambiguous.
    header = json.dumps(dict(shape=list(data.shape), dtype=data.dtype.str), sort_keys=True).encode()
    h = hashlib.sha256(header + b'\0' + np.ascontiguousarray(data).tobytes()).hexdigest()
    if record.get('array_sha256') != h:
        raise ValueError('EARTH REFERENCE HOLD: numeric member content changed')
    return data, h


def _earth_inventory(row, families, stage, asset, input_hashes, project):
    import numpy as np
    inv = json.loads(asset(row.get('family_inventory')).read_text(encoding='utf-8-sig'))
    if not isinstance(inv, dict) or inv.get('schema') != 'earth-family-inventory-v1':
        raise ValueError('EARTH REFERENCE HOLD: unparsed/unknown family inventory')
    generation = row.get('generation_id')
    if not isinstance(generation, str) or not generation or (inv.get('stage'), inv.get('generation_id')) != (stage, generation):
        raise ValueError('EARTH REFERENCE HOLD: family inventory stage/generation mismatch')
    labels, _ = _earth_array(inv.get('labels'), asset)
    affected, _ = _earth_array(row.get('affected_mask'), asset)
    if affected.dtype.kind != 'b' or labels.dtype.kind not in 'iu' or labels.shape != affected.shape or not affected.any():
        raise ValueError('EARTH REFERENCE HOLD: invalid actual class/affected masks')
    codes = inv.get('family_codes', {})
    if (not isinstance(codes, dict) or set(codes) != set(families)
        or any(type(v) is not int or v <= 0 for v in codes.values())
        or len(set(codes.values())) != len(codes)):
        raise ValueError('EARTH REFERENCE HOLD: ambiguous family codes')
    counts = {family: int(np.count_nonzero(affected & (labels == code))) for family, code in codes.items()}
    if any(n == 0 for n in counts.values()) or sum(counts.values()) != int(affected.sum()) or inv.get('affected_counts') != counts:
        raise ValueError('EARTH REFERENCE HOLD: missing/extra/miscounted affected family coverage')
    terrain = inv.get('terrain')
    p = asset(terrain)
    if input_hashes is not None:
        actual = {str((Path(project)/name).resolve()): value for name, value in input_hashes.items()}
        if actual.get(str(p)) != terrain['sha256']:
            raise ValueError('EARTH REFERENCE HOLD: inventory is not bound to a stage input')
    return inv


def _earth_usage(row, refs, families, stage, asset):
    """Read prior/current use and enumerate overlap, without inventing a reuse quota."""
    import math
    rec = row.get('reference_usage_ledger')
    ledger = json.loads(asset(rec).read_text(encoding='utf-8-sig'))
    if not isinstance(ledger, dict) or ledger.get('schema') != 'earth-reference-usage-v1' or not isinstance(ledger.get('entries'), list):
        raise ValueError('EARTH REFERENCE HOLD: unparsed/unknown reference usage history')
    entries = ledger['entries']; ids = set(); current = []
    leaves = {major+'/'+sub for major, subs in EARTH_TERRAIN_SUBCLASSES.items() for sub in subs}
    def bounds(b):
        if (not isinstance(b, list) or len(b) != 4 or any(type(x) not in (int, float) or not math.isfinite(x) for x in b)
            or not (-180 <= b[0] < b[2] <= 180 and -90 <= b[1] < b[3] <= 90)):
            raise ValueError('EARTH REFERENCE HOLD: invalid bounds; split antimeridian footprints explicitly')
        return b
    for entry in entries:
        if not isinstance(entry, dict) or any(not isinstance(entry.get(k), str) or not entry[k] for k in
                ('usage_id', 'generation_id', 'stage', 'family', 'reference_id', 'example_key', 'transform_id')):
            raise ValueError('EARTH REFERENCE HOLD: incomplete typed reference use')
        if entry['usage_id'] in ids or entry['family'] not in leaves or entry.get('status') not in ('planned', 'retained', 'rejected'):
            raise ValueError('EARTH REFERENCE HOLD: duplicate/unclassified use history')
        ids.add(entry['usage_id']); bounds(entry.get('bounds_wgs84'))
        if (entry['generation_id'], entry['stage'], entry['status']) == (row['generation_id'], stage, 'planned'):
            current.append(entry)
    expected = {(f, r) for f in families for r in row['seed_adaptation'][f]['reference_ids']}
    if {(e['family'], e['reference_id']) for e in current} != expected:
        raise ValueError('EARTH REFERENCE HOLD: use history omits/substitutes planned seed assignment')
    for e in current:
        ref = next(r for r in refs[e['family']] if r['id'] == e['reference_id'])
        b = bounds(ref.get('bounds_wgs84')); a = e['bounds_wgs84']
        if e['example_key'] != ref['example_key'] or not (b[0] <= a[0] < a[2] <= b[2] and b[1] <= a[1] < a[3] <= b[3]):
            raise ValueError('EARTH REFERENCE HOLD: use outside declared source geography')
    overlaps = set()
    for a in current:
        for b in entries:
            if a['usage_id'] == b['usage_id'] or b['status'] == 'rejected':
                continue
            x, y = a['bounds_wgs84'], b['bounds_wgs84']
            if max(x[0], y[0]) < min(x[2], y[2]) and max(x[1], y[1]) < min(x[3], y[3]):
                overlaps.add(tuple(sorted((a['usage_id'], b['usage_id']))))
    return dict(ledger_sha256=rec['sha256'], overlapping_uses=[list(p) for p in sorted(overlaps)])
'''
body = raw.replace("'plains': ('humid_dissected',", "'plains': ('rolling_dendritic', 'humid_dissected',")
mark = 'def earth_reference_evidence('
body = body.replace(mark, extra+'\n\n'+mark, 1)
body = body.replace("    asset(row.get('family_inventory'))\n    asset(row.get('reference_usage_ledger'))", "    _earth_inventory(row, families, stage, asset, input_hashes, project)")
body = body.replace("            asset(ref.get('dem')); asset(ref.get('scientific_image'))\n            need(ref['dem']['sha256'] not in dem_hashes, 'duplicate DEM example')\n            dem_hashes.add(ref['dem']['sha256'])", "            dem = ref.get('dem')\n            dem_path = asset(dem); asset(ref.get('scientific_image'))\n            if dem_path.suffix.lower() in ('.npz', '.npy'):\n                _, dem_identity = _earth_array(dem, asset)\n            else:\n                need(dem.get('member') is None, 'member selection only supported on verified NPZ')\n                dem_identity = dem['sha256']\n            need(dem_identity not in dem_hashes, 'duplicate DEM example')\n            dem_hashes.add(dem_identity)")
body = body.replace("    # The AFTER receipt", "    usage = _earth_usage(row, refs, families, stage, asset)\n    # The AFTER receipt", 1)
body = body.replace("    terrain = proof.get('terrain', [])", "    reuse = proof.get('reuse_assessment', {})\n    need(reuse.get('ledger_sha256') == usage['ledger_sha256']\n         and reuse.get('overlapping_uses') == usage['overlapping_uses']\n         and isinstance(reuse.get('rationale'), str) and reuse['rationale'].strip(),\n         'reuse assessment omits or misbinds measured geographic overlap')\n    terrain = proof.get('terrain', [])", 1)
old = {n.name: ast.dump(n) for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)}
new = {n.name: ast.dump(n) for n in ast.parse(body).body if isinstance(n, ast.FunctionDef)}
assert all(new[k] == v for k, v in old.items() if k != 'earth_reference_evidence')
assert '_earth_inventory(row' in body and 'dem_identity not in dem_hashes' in body
data = ('# REUSE CHECK v10: parse actual inventory/use and numeric members; see patcher.\n'+body).encode()
out = HERE/'s13_complete_v10.py'
if out.exists():
    assert out.read_bytes() == data
else:
    out.write_bytes(data)
print(out.name, hashlib.sha256(data).hexdigest())
chain = (HERE/'c1_s12_medium_chain_v47.py').read_text(encoding='utf-8')
assert chain.count('import s13_complete_v9 as COMPLETE') == 1
changed = chain.replace('import s13_complete_v9 as COMPLETE', 'import s13_complete_v10 as COMPLETE')
ast.parse(changed)
out = HERE/'c1_s12_medium_chain_v48.py'
data = changed.encode()
if out.exists():
    assert out.read_bytes() == data
else:
    out.write_bytes(data)
print(out.name, hashlib.sha256(data).hexdigest())
