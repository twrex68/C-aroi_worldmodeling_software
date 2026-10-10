"""Check global context across strip sizes and independent closed-component crops."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_source_context_verification_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for row in cfg['inputs'].values():
        if file_identity(ROOT/row['path'])['sha256'] != row['sha256']:
            raise ValueError('Input identity mismatch')
    original = load_json(ROOT/cfg['inputs']['context']['path'])
    source = original['inputs']
    paths = {k: ROOT/v['path'] for k,v in source.items()}
    for key, p in paths.items():
        if file_identity(p)['sha256'] != source[key]['sha256']:
            raise ValueError('Changed raw input')
    checks = []
    def check(name, value):
        checks.append(dict(check=name, passed=bool(value)))
    # Independent scipy reference: adversarial corner-only joins, components
    # that merge after several strips, empty strips and edge-touching objects.
    rng = np.random.default_rng(92341)
    mask = rng.random((41, 37)) < .23
    mask[4:36, 4] = True; mask[5:35, 20] = True; mask[34,4:21] = True
    mask[16:18] = False
    mask[0,0] = True; mask[1,1] = True
    zz = rng.standard_normal(mask.shape).astype(np.float32)
    lab, n = ndi.label(mask, np.ones((3,3), bool))
    box = [0,41,0,37]
    for step in (1, 3, 7, 16):
        builder = context.Components(37, [box])
        for y in range(0,41,step):
            builder.add(mask[y:y+step], y, zz[y:y+step], zz[y:y+step]+7)
        stats, windows = builder.finish(box)
        check('fixture_labels_step_'+str(step), n == stats['n_components'] and np.array_equal(windows[0], lab))
        good = True
        for row in stats['records']:
            yy, xx = np.nonzero(lab == row['label'])
            good &= row['px'] == len(yy) and row['sum_y'] == int(yy.sum()) and row['sum_x'] == int(xx.sum())
            good &= row['z13_min'] == float(zz[yy,xx].min()) and row['reference_max'] == float((zz+7)[yy,xx].max())
        check('fixture_reductions_step_'+str(step), good)
    # An alternate strip size changes all merge boundaries. This is a
    # partition-invariance check, not an independent labelling algorithm.
    fresh, arrays = context.scan(paths['partition'], paths['z13'], paths['reference'],
        [w['bbox'] for w in original['windows']], cfg['context_bbox'], block_rows=113)
    check('native_shape', fresh['native_shape'] == original['native_shape'])
    for key in original['components']:
        check('native_component_context_'+key, fresh['components'][key] == original['components'][key])
    for win, data in zip(original['windows'], arrays):
        payload = ROOT/win['payload']['path']
        check('payload_identity_'+win['id'], file_identity(payload)['sha256'] == win['payload']['sha256'])
        with np.load(payload, allow_pickle=False) as saved:
            check('native_window_'+win['id'], all(np.array_equal(saved[k],v) for k,v in data.items()))
    # Complete selected stamp components can also be checked independently
    # with ordinary scipy on their true global bounding boxes plus a water/land
    # halo; the continent-wide land body is covered by the strip checks above.
    selected = []
    for key, cls_code in (('range_stamp',4),('lone_stamp',5),('hill_stamp',6)):
        labels = set(v for w in original['windows'] for v in w['component_labels'][key])
        for row in original['components'][key]['records']:
            if row['label'] in labels:
                y0,y1,x0,x1 = row['bbox']
                selected.append((key, cls_code, row, [max(0,y0-1),min(fresh['native_shape'][0],y1+1),max(0,x0-1),min(fresh['native_shape'][1],x1+1)]))
    crops = reader.member_crops(paths['partition'], 'cls', [x[3] for x in selected])
    z13 = np.load(paths['z13'], mmap_mode='r', allow_pickle=False)
    ref = np.load(paths['reference'], mmap_mode='r', allow_pickle=False)
    independent = []
    for (key, code, row, box), cls in zip(selected, crops):
        y0,y1,x0,x1 = box
        labels, _ = ndi.label(cls == code, np.ones((3,3),bool))
        yy,xx = divmod(row['first'], fresh['native_shape'][1])
        m = labels == labels[yy-y0,xx-x0]
        cy,cx = np.nonzero(m)
        stats = dict(px=int(m.sum()),sum_y=int((cy+y0).sum()),sum_x=int((cx+x0).sum()),
            bbox=[int(cy.min()+y0),int(cy.max()+y0+1),int(cx.min()+x0),int(cx.max()+x0+1)],
            z13_min=float(z13[y0:y1,x0:x1][m].min()),z13_max=float(z13[y0:y1,x0:x1][m].max()),
            reference_max=float(ref[y0:y1,x0:x1][m].max()))
        ok = all(row[k] == v for k,v in stats.items())
        check('closed_component_'+key+'_'+str(row['label']), ok)
        independent.append(dict(kind=key,label=row['label'],stats=stats))
    unchanged = all(file_identity(paths[k])['sha256'] == v['sha256'] for k,v in source.items())
    check('raw_inputs_unchanged', unchanged)
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        independent_closed_components=independent, full_source_stage_complete=False,
        scope='Global component context only. Alternate strips check partition invariance; synthetic and seven closed native stamp components use independent scipy reference.'))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker,
        extra_sources=(Path(context.__file__),Path(reader.__file__),Path(inventory.__file__))))
