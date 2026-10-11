"""Global source classification of enclosed mountain gaps, streamed by native row."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_enclosed_holes_v1.json'


def masks(cls, lake, bits):
    protect = ((bits & np.uint8(0xBF)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake > 0)
    sea = np.isin(cls, (0, 1, 2))
    mountains = np.isin(cls, (4, 5, 6))
    candidates = np.isin(cls, (11, 12)) & ~protect & (lake == 0)
    bad = ~(mountains | candidates | (protect & ~sea)) | sea | (lake > 0)
    return candidates, bad


def scan(source, boxes, cell_area, max_area, rows=64):
    h, w = source.shape; builder = context.Components(w, boxes)
    current = source.rows(min(rows, h)); consumed = len(current['cls']); y = 0
    previous_bad = np.zeros((1, w), bool)
    while current is not None:
        count = min(rows, h-consumed)
        following = source.rows(count) if count else None
        consumed += count
        hc, bad = masks(current['cls'], current['lake_id'], current['protect'])
        next_bad = masks(following['cls'][:1], following['lake_id'][:1], following['protect'][:1])[1] if following is not None else np.zeros((1, w), bool)
        full_bad = np.concatenate((previous_bad, bad, next_bad), axis=0)
        touches = ndi.binary_dilation(full_bad, np.ones((3, 3), bool))[1:-1] & hc
        builder.add(hc, y, touches.astype(np.float32), (current['cls'] == 11).astype(np.float32))
        previous_bad = bad[-1:].copy(); y += len(hc); current = following
    source.close()
    stats, labels = builder.finish([0, h, 0, w])
    rows_out = []; accepted = np.zeros(stats['n_components']+1, bool)
    for r in stats['records']:
        yes = r['px']*cell_area <= max_area and r['z13_max'] == 0.
        accepted[r['label']] = yes
        rows_out.append([r['label'], r['px'], int(r['z13_max'] > 0), *r['bbox'], r['first']])
    return dict(n_components=stats['n_components'], component_columns=['label', 'cells', 'touches_bad', 'y0', 'y1', 'x0', 'x1', 'first_native_index'],
                components=rows_out, accepted_labels=np.flatnonzero(accepted).tolist(),
                accepted_cells=sum(r[1] for r in rows_out if accepted[r[0]])), labels, [accepted[a] for a in labels]


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    if cfg['hole_max_km2'] != 1000. or cfg['hole_max_margin_km2'] != 1000.:
        raise ValueError('This proof uses equal inherited area thresholds; unequal thresholds need the class-11 mean')
    raw = load_json(paths['context']); geom = load_json(paths['provinces']); boxes = [w['bbox'] for w in raw['windows']]
    source = context.Members({'cls': (paths['partition'], 'cls'), 'lake_id': (paths['partition'], 'lake_id'),
                              'protect': (paths['aux'], 'protect')})
    result, labels, holes = scan(source, boxes, geom['dy_km']*geom['dx_km'], 1000.)
    records = []
    for w, lab, hole in zip(raw['windows'], labels, holes):
        p = report.with_name(w['id']+'_enclosed_holes.npz')
        with p.open('xb') as f:
            np.savez_compressed(f, source_hole_component=lab, hole_enclosed=hole, native_bbox=np.array(w['bbox'], np.int32))
        records.append(dict(id=w['id'], bbox=w['bbox'], enclosed_cells=int(hole.sum()),
            candidate_component_ids=np.unique(lab[lab > 0]).tolist(), payload=dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p))))
    checks = [dict(check='unchanged_'+k, passed=file_identity(p)['sha256'] == cfg['inputs'][k]['sha256']) for k, p in paths.items()]
    out = report.with_name('CARRAND_ENCLOSED_HOLES_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], native_shape=raw['native_shape'], windows=records, checks=checks,
        hole_max_km2=1000., cell_km2=geom['dy_km']*geom['dx_km'], **result,
        scope='Original global 8-connected source-hole IDs, size and bad-neighbour classification. Equal 1000 km2 thresholds make the class-11 fraction immaterial. No margin uplift or final ownership applied.'))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        holes=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker,
        extra_sources=(Path(context.__file__), Path(inventory.__file__))))
