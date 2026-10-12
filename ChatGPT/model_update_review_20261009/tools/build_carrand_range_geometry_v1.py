"""Original complete-range p/q/u equations; before fabric, holes and carry."""
import argparse
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read
from inspect_carrand_source_support_v1 import member_crops
from verify_carrand_global_pass_support_v1 import packed_crops


def source_equations(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('comp_norm_filled', 'asym_peak', 'smoothstep')]
    assert len(funcs) == 3
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    loop = next(n for n in main.body if isinstance(n, ast.For) and ast.unparse(n.target) == 'rid')
    start = next(i for i,n in enumerate(loop.body) if ast.unparse(n).startswith('rr = ruled.get'))
    end = next(i for i,n in enumerate(loop.body) if ast.unparse(n).startswith('u[ys, xs] = s'))
    return compile(ast.Module(funcs, []), str(path)+'[range-functions]', 'exec'), compile(ast.Module(loop.body[start:end], []), str(path)+'[range-shape]', 'exec')


def worker(report, profile):
    cfg = load_json(profile)
    for k,r in cfg['inputs'].items():
        assert file_identity(ROOT/r['path'])['sha256'] == r['sha256'], k
    registry = read(cfg['inputs']['registry']); holes = read(cfg['inputs']['holes'])
    assert registry['passed'] and holes['passed']
    h,w = registry['native_shape']; by_id = {r['range_id']:r for r in registry['ranges']}
    z13 = np.load(ROOT/cfg['inputs']['z13']['path'], mmap_mode='r', allow_pickle=False)
    funcs, code = source_equations(ROOT/cfg['inputs']['source']['path'])
    checks = {}; rows = []
    for rid in cfg['range_ids']:
        rec = by_id[rid]; b = rec['bbox']; halo = 32
        box = [max(0,b[0]-halo), min(h,b[1]+halo), max(0,b[2]-halo), min(w,b[3]+halo)]
        assert (box[1]-box[0])*(box[3]-box[2]) < 2_300_000
        cls = member_crops(ROOT/cfg['inputs']['partition']['path'], 'cls', [box])[0]
        owner = member_crops(ROOT/cfg['inputs']['ranges']['path'], 'owner', [box])[0]
        mask = (cls == 4)&(owner == rid); del cls,owner
        fill = packed_crops(holes['payloads']['membership'], 'packed_hole_enclosed', [box])[0]
        zbox = [max(0,box[0]-8), min(h,box[1]+8), max(0,box[2]-8), min(w,box[3]+8)]
        closed = ndi.grey_closing(np.asarray(z13[zbox[0]:zbox[1],zbox[2]:zbox[3]]), size=(9,9))
        closed = closed[box[0]-zbox[0]:box[1]-zbox[0],box[2]-zbox[2]:box[3]-zbox[2]].copy()
        env = dict(np=np, ndimage=ndi); exec(funcs, env)
        ys,xs,p,q,lo = env['comp_norm_filled'](closed,mask,fill)
        distance = ndi.distance_transform_edt(mask|fill)[mask]
        sides = []
        if box[0]>0:sides.append(ys+1)
        if box[1]<h:sides.append(box[1]-box[0]-ys)
        if box[2]>0:sides.append(xs+1)
        if box[3]<w:sides.append(box[3]-box[2]-xs)
        clearance = float(np.min(np.minimum.reduce(sides)-distance))
        checks[f'range_{rid}_complete_membership'] = len(ys) == rec['cells']
        checks[f'range_{rid}_complete_closed_height_reductions'] = lo == rec['closed_z13_min'] and float(closed[mask].max()) == rec['closed_z13_max']
        checks[f'range_{rid}_omitted_distance_strictly_farther'] = clearance > 0
        env.update(ys=ys+box[0], xs=xs+box[2], p=p, q=q, code=rec['family_code'], rid=rid,
                   ruled={rid:dict(front_bearing_deg=rec['front_bearing_deg'])})
        exec(code,env)
        raw_u = np.asarray(env['s'],np.float32)
        checks[f'range_{rid}_finite_positive_raw_u'] = bool(np.isfinite(raw_u).all() and (raw_u>0).all())
        checks[f'range_{rid}_normalized_geometry'] = bool((p>=0).all() and (p<=1).all() and (q>0).all() and q.max()==1)
        assert all(checks.values()), checks
        dest=report.parent/f'RANGE_{rid:02d}_RAW_GEOMETRY_v1.npz'
        with dest.open('xb') as f:
            np.savez_compressed(f, native_index=((ys+box[0])*w+xs+box[2]).astype(np.int32), p=p, q=q, raw_u_shape=raw_u)
        rows.append(dict(range_id=rid,cells=len(ys),source_bbox=b,edt_bbox=box,closed_height_bbox=zbox,
            maximum_edge_distance_pixels=float(distance.max()),minimum_omitted_distance_clearance_pixels=clearance,
            raw_u_min_max=[float(raw_u.min()),float(raw_u.max())],
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
        del closed,mask,fill,distance,p,q,raw_u,ys,xs,env
    dest=report.parent/'CARRAND_RANGE_GEOMETRY_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,ranges=rows,
        scope='Original unmodified C29 complete-range geometry and raw uplift. Global native projection, all enclosed-hole membership, complete p/q normalization and finite morphology support are preserved. This precedes fabric, protection, hole smoothing, base carry, growth and final fitting.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True)
    parsed,_=parser.parse_known_args()
    # The child report is worker.json in the parent's immutable .work folder.
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json')
    assert stem.startswith('carrand_range_geometry_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
