"""Count baseline-half drops on the retained initial witness, read-only.

REUSE CHECK: ia14/inspect_constraints.py already defines complete interior
measurement support and numerical near-binding. ia14/audit_saved.py verifies
all retained physical edges. Reuse those masks, fields and exact definitions;
add only the requested half-positive-baseline-fall cross-tabulation. Do not
alter frozen evidence, call a producer, generate heights or infer causality.
"""
import argparse
import hashlib
import json
import traceback
from pathlib import Path

p = argparse.ArgumentParser()
for name in ('root', 'work', 'out'):
    p.add_argument('--' + name, type=Path, required=True)
a = p.parse_args()
a.work.mkdir()
a.out.mkdir()
D = Path(__file__).resolve().parent
read = lambda path: json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


try:
    import numpy as np

    audit_path = D.parent / 'ia14/audit_r1/out/VERIFY.json'
    constraints_path = D.parent / 'ia14/constraints_r1/out/CONSTRAINTS.json'
    identities = {str(path.relative_to(a.root)): sha(path) for path in
                  (audit_path, constraints_path, Path(__file__).resolve())}
    audit, constraints = read(audit_path), read(constraints_path)
    assert audit['passed'] and constraints['passed']
    assert constraints['audit_sha256'] == sha(audit_path)
    blob = a.root / audit['candidate_blob_path']
    blob.resolve(strict=True).relative_to(a.root.resolve(strict=True))
    expected_hash = audit['candidate_blob_sha256']
    assert constraints['candidate_blob_sha256'] == expected_hash
    assert sha(blob) == expected_hash

    keys = ('baseline_m', 'initial_m', 'initial_witness_receiver',
            'initial_witness_drop_m', 'measurement_mask')
    with np.load(blob, allow_pickle=False) as source:
        fields = {key: source[key] for key in keys}
    shape = fields['baseline_m'].shape
    assert len(shape) == 2 and all(v.shape == shape for v in fields.values())
    assert fields['baseline_m'].dtype == fields['initial_m'].dtype == np.dtype('float32')
    assert fields['initial_witness_receiver'].dtype == np.dtype('int32')
    assert fields['initial_witness_drop_m'].dtype == np.dtype('float64')
    assert fields['measurement_mask'].dtype == np.dtype(bool)
    h, w = shape
    n = h * w
    assert n == audit['cells'] == constraints['cells']
    base, initial, receiver, drops, mask = [fields[k].ravel() for k in keys]
    names = ('edges', 'near_binding', 'positive_baseline_fall',
             'half_positive_baseline_fall', 'near_binding_half_positive_baseline_fall')
    directions = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    counts = {name: 0 for name in names}
    bins = {str(d): {name: 0 for name in names} for d in directions}
    chunk = 200000
    for first in range(0, n, chunk):
        last = min(first + chunk, n)
        for values in (base[first:last], initial[first:last], drops[first:last]):
            assert np.isfinite(values).all()
        rec = receiver[first:last]
        assert np.all((rec >= -1) & (rec < n))
        ids = np.arange(first, last)
        use = mask[first:last] & (rec >= 0)
        ii, jj = ids[use], rec[use]
        interior = mask[jj]
        ii, jj = ii[interior], jj[interior]
        declared = drops[ii]
        slack = initial[ii].astype(float) - initial[jj].astype(float) - declared
        assert np.all(slack >= 0) and np.all(declared > 0)
        ulp = (np.abs(np.spacing(initial[ii])).astype(float)
               + np.abs(np.spacing(initial[jj])).astype(float))
        near = slack <= ulp
        fall = base[ii].astype(float) - base[jj].astype(float)
        positive = fall > 0
        half = positive & (declared == 0.5 * fall)
        dy, dx = jj // w - ii // w, jj % w - ii % w
        assert np.all(np.maximum(abs(dy), abs(dx)) == 1)
        populations = dict(edges=np.ones(len(ii), bool), near_binding=near,
            positive_baseline_fall=positive, half_positive_baseline_fall=half,
            near_binding_half_positive_baseline_fall=near & half)
        for name, population in populations.items():
            counts[name] += int(np.count_nonzero(population))
        for direction in directions:
            within = (dy == direction[0]) & (dx == direction[1])
            for name, population in populations.items():
                bins[str(direction)][name] += int(np.count_nonzero(within & population))

    prior = constraints['phases']['initial']
    assert counts['edges'] == prior['interior_edges']
    assert counts['near_binding'] == prior['near_binding_edges']
    for direction, values in bins.items():
        assert values['edges'] == prior['directions'][direction]['edges']
        assert values['near_binding'] == prior['directions'][direction]['near_binding']
    for name in names:
        assert counts[name] == sum(values[name] for values in bins.values())
    assert sha(blob) == expected_hash
    for rel, digest in identities.items():
        assert sha(a.root / rel) == digest, rel

    result = dict(passed=True, candidate_blob_path=audit['candidate_blob_path'],
        candidate_blob_sha256=expected_hash, source_identities=identities,
        shape=list(shape), cells=n, loaded_fields=list(keys),
        loaded_array_bytes=sum(v.nbytes for v in fields.values()), chunk_cells=chunk,
        measurement_cells=int(mask.sum()), counts=counts, directions=bins,
        half_positive_fall_fraction_of_all_edges=counts['half_positive_baseline_fall']/counts['edges'],
        half_positive_fall_fraction_of_near_binding=counts['near_binding_half_positive_baseline_fall']/counts['near_binding'],
        near_binding_fraction_of_half_positive_fall=(counts['near_binding_half_positive_baseline_fall']/counts['half_positive_baseline_fall']
                                                    if counts['half_positive_baseline_fall'] else None),
        near_binding_definition='Nonnegative stored witness slack <= sum of absolute float32 endpoint spacings.',
        half_fall_definition='Positive original baseline fall and stored drop exactly equals half that float64 endpoint difference.',
        support='All retained measurement-mask edges with both endpoints on the measurement mask.',
        prior_interior_and_near_binding_counts_reproduced=True,
        real_terrain_generated=False, production_change=False, scientific_acceptance=False,
        limitations=['This cross-tabulation is association, not an isolated causal experiment.',
            'Exact half-fall equality does not distinguish a tie where half fall also equals the nominal grade-length drop.',
            'No source qualification, descriptor target, new mask, terrain or image.'])
    target = a.out / 'REPORT.json'
    target.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    assert read(target) == result
except BaseException:
    (a.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
