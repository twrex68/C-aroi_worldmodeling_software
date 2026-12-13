"""Verify the saved proposal against the independent native transects and both gate records."""
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def check():
    path, = HERE.glob('render_r*/out/CANDIDATE.json')
    probe, = HERE.glob('probe_r*/out/GEOMETRY.json')
    plate = path.with_name('BOUNDARY.png')
    candidate, measured = read(path), read(probe)
    assert candidate['probe_sha256'] == sha256(probe.read_bytes()).hexdigest()
    assert candidate['plate_sha256'] == sha256(plate.read_bytes()).hexdigest()
    assert candidate['status'] == 'PROPOSED_FOR_AUTHOR_REVIEW' and not candidate['terrain_changed'] and not candidate['accepted']
    assert candidate['source_records'] == measured['source_records']
    gates = [read(HERE / (p.parents[1].name + '_owner.obligations.json')) for p in (probe, path)]
    assert all(g['allowed'] for g in gates) and gates[0]['declaration'] == gates[1]['declaration']
    assert gates[0]['registry_sha256'] == gates[1]['registry_sha256'] == sha256((HERE.parents[1] / 'obligations/REGISTRY.json').read_bytes()).hexdigest()
    for p in (probe, path):
        result = read(HERE / (p.parents[1].name + '_owner.result.json'))
        assert result['exit_code'] == result['accounting']['active_processes'] == 0
    with Image.open(plate) as im:
        assert im.format == 'PNG' and im.size == (1800, 1290)
        im.verify()
    geometry = next(v for v in [candidate, *candidate.values()] if isinstance(v, dict) and 'selected_mask_y_xruns' in v)
    assert geometry['e021_dry_native_cells'] == measured['district_dry_count']
    assert geometry['e021_dry_lp8_native_cells'] == measured['district_lp8_dry'] == 0
    assert 0 <= geometry['selected_lake_country_native_cells'] <= geometry['selected_native_cells']
    rows = dict(geometry['selected_mask_y_xruns'])
    assert len(rows) == len(geometry['selected_mask_y_xruns'])
    assert sum(r-l for spans in rows.values() for l,r in spans) == geometry['selected_native_cells']
    tested = 0
    for y, all_features in measured['dry_native_row_spans_x0_x1'].items():
        for l,r in rows.get(int(y), []):
            assert l < r and any(a <= l and r <= b for a,b in all_features['E021'])
            tested += r-l
    assert tested > 0 and geometry['northern_limit_segments']
    print(f"{geometry['selected_native_cells']:,} proposed cells; {tested:,} checked on independent native transects. Image and source hashes match.")


if __name__ == '__main__':
    check()
