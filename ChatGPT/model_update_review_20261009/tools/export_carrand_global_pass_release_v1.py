"""Bound whole-native C29 pass release using guaranteed/possible upland support.

An uncertain island assignment is never silently treated as plain. A whole pass
is certified only when the lower and upper support select the same component.
"""
import ast
from contextlib import ExitStack
from pathlib import Path
import zipfile
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from carrand_lone_membership_v1 import ReturningComponents, final_map

PROFILE = PKG/'profiles/carrand_global_pass_release_v1.json'


def writer(stack, path, member, shape, dtype):
    archive = stack.enter_context(zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6))
    stream = stack.enter_context(archive.open(member+'.npy', 'w', force_zip64=True))
    np.lib.format.write_array_header_1_0(stream, dict(descr=np.dtype(dtype).str, fortran_order=False, shape=shape))
    return stream


def support(values, start, regions):
    cls = values['cls']
    wet = np.isin(cls, (0, 1, 2, 3)) | (values['lake_id'] > 0)
    held = ((values['protect'] & np.uint8(0xbf)) > 0) | wet
    free = ~held & ~np.isin(cls, (4, 5))
    # Fjord assignments are kept by the island recipe. Region/lone assignments
    # can change upland type but remain uplands through the later island pass.
    lower = (values['district'] > 0) & free & np.isin(cls, (6, 8, 9, 11, 12))
    regional = np.zeros(cls.shape, bool)
    for b, m in regions:
        lo, hi = max(start, b[0]), min(start+len(cls), b[1])
        if lo < hi:
            regional[lo-start:hi-start, b[2]:b[3]] |= m[lo-b[0]:hi-b[0]]
    lower |= (values['lones'] | regional) & free & np.isin(cls, (6, 8, 9, 12))
    upper = lower | (values['nonmain'] & free & np.isin(cls, (6, 8, 9, 11, 12)))
    return lower, upper


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    old = read(cfg['inputs']['pass_context'])
    source_text = (ROOT/cfg['inputs']['source']['path']).read_text(encoding='utf-8')
    assert 'u[upl_all] = np.clip(u[upl_all], 1e-4, None)' in source_text
    args = read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args']
    for flag in ('--release-upland-passes', '--island-contract-keep-fjord', '--lone-uplands', '--regions'):
        assert flag in args, flag
    assert '--canyons' not in args
    tree = ast.parse(source_text)
    near_node = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'PASS_NEAR_PX' for t in n.targets))
    constants = {}; exec(compile(ast.Module([near_node], []), '<source-pass-radius>', 'exec'), constants)
    radius = constants['PASS_NEAR_PX']; assert radius == 6
    regions = []
    for key in cfg['region_inputs']:
        r = read(cfg['inputs'][key]); a = arrays(r['payload'])
        regions.append((r['region']['native_bbox'], a['m'] > .01)); del a
    lone = read(cfg['inputs']['lones'])['payloads']['accepted_membership']
    land = read(cfg['inputs']['land'])['payloads']['nonmain_land']
    for ref in (lone, land):
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    paths = {k: ROOT/r['path'] for k, r in cfg['inputs'].items()}
    source = Members(dict(cls=(paths['partition'], 'cls'), lake_id=(paths['partition'], 'lake_id'),
                          protect=(paths['aux'], 'protect'), district=(paths['districts'], 'lp')))
    packed = Members(dict(lones=(ROOT/lone['path'], 'packed_accepted_cluster'), nonmain=(ROOT/land['path'], 'packed_nonmain_land')))
    h, w = source.shape; assert packed.shape == (h, w//8)
    builder = ReturningComponents(w, [])
    destinations = {k: report.parent/('CARRAND_GLOBAL_'+n+'_v1.npz') for k, n in
                    (('lower', 'UPLAND_LOWER'), ('upper', 'UPLAND_UPPER'), ('provisional', 'PASS_PROVISIONAL'))}
    counts = {'lower': 0, 'upper': 0}; buf = None; origin = consumed = 0
    with ExitStack() as stack:
        streams = {k: writer(stack, destinations[k], 'packed_upland_'+k, (h, w//8), 'uint8') for k in ('lower', 'upper')}
        labels_out = writer(stack, destinations['provisional'], 'provisional_pass_component', (h, w), 'int32')
        for y in range(0, h, 64):
            stop = min(h, y+64); lo = max(0, y-radius); hi = min(h, stop+radius)
            if buf is not None:
                buf = {k: v[lo-origin:].copy() for k, v in buf.items()}
            origin = lo; more = source.rows(hi-consumed)
            more.update({k: np.unpackbits(a, axis=1, count=w, bitorder='little').astype(bool) for k, a in packed.rows(hi-consumed).items()})
            buf = more if buf is None else {k: np.concatenate((buf[k], more[k])) for k in buf}; consumed = hi
            lower, upper = support(buf, origin, regions); sl = slice(y-origin, stop-origin)
            near_lo = ndi.maximum_filter(lower, size=2*radius+1, mode='constant')[sl]
            near_hi = ndi.maximum_filter(upper, size=2*radius+1, mode='constant')[sl]
            labels = builder.add(buf['cls'][sl] == 7, y, near_lo.astype(np.float32), near_hi.astype(np.float32))
            labels_out.write(labels.tobytes())
            for key, mask in (('lower', lower), ('upper', upper)):
                core = mask[sl]; counts[key] += int(core.sum())
                streams[key].write(np.packbits(core, axis=1, bitorder='little').tobytes())
    source.close(); packed.close()
    stats, _ = builder.finish([0, h, 0, w]); mapping = final_map(builder, stats)
    geometry = ('label', 'first', 'px', 'sum_y', 'sum_x', 'bbox', 'centroid_yx')
    previous = old['native_pass_components']
    checks = dict(all_eight_complete_regions_used=len(regions) == 8,
                  complete_class7_geometry_matches_original=stats['n_components'] == previous['n_components'] and
                  stats['pixels'] == previous['pixels'] and all(all(a[k] == b[k] for k in geometry) for a, b in zip(stats['records'], previous['records'])))
    rows = []; release = np.zeros(stats['n_components']+1, bool); uncertain = release.copy()
    for r in stats['records']:
        low, high = r['z13_max'] > 0, r['reference_max'] > 0
        assert not low or high
        release[r['label']] = low; uncertain[r['label']] = high and not low
        rows.append({**{k: r[k] for k in geometry}, 'selected_by_lower': low, 'selected_by_upper': high,
                     'release_certified': low == high, 'source_pass_col': low if low == high else None})
    final = report.parent/'CARRAND_GLOBAL_PASS_RELEASE_v1.npz'
    with final.open('xb') as f:
        np.savez_compressed(f, provisional_to_final=mapping, released_final_id=release, uncertain_final_id=uncertain)
    destinations['classification'] = final
    checks['lower_support_subset_count'] = counts['lower'] <= counts['upper']
    checks['all_original_components_retained'] = len(rows) == previous['n_components']
    assert all(checks.values()), checks
    payloads = {k: dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p)) for k, p in destinations.items()}
    control = report.parent/'CARRAND_GLOBAL_PASS_RELEASE_v1.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h, w], radius=radius,
        prepass_upland_support_cells=counts, components=rows, payloads=payloads,
        released_components=int(release.sum()), uncertain_components=int(uncertain.sum()),
        certified_unreleased_components=len(rows)-int(release.sum())-int(uncertain.sum()),
        all_pass_release_decisions_certified=not bool(uncertain.any()),
        scope='Whole-native source class-7 component selection. Lower support is guaranteed fjord/lone/region upland; upper additionally allows every eligible-class nonmain island cell. Equal component decisions prove source release without assuming island recipe outcomes. Numeric fields, held driver saddle geometry, actual growth groups and fitting support remain separate.'))
    write_new_json(report, dict(passed=True, checks=checks, control=dict(path=control.relative_to(ROOT).as_posix(), **file_identity(control))))


if __name__ == '__main__':
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
