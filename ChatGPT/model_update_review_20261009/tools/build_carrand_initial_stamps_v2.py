"""Fresh Stage C stamp prelude from raw heights and global component context.

These named intermediate terms intentionally are not a runnable uplift field:
seed/fabric noise, regional ownership and the subsequent source passes remain.
"""
import ast
from pathlib import Path
import numpy as np
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_initial_stamps_v2.json'


def extract_source_blocks(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    main = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    # Reuse the actual C26 arithmetic, with global component reductions
    # supplied by the verified context. Later fabric/region passes are separate.
    blocks = {}
    for n in main.body:
        if isinstance(n,ast.If) and isinstance(n.test,ast.Name):
            name = n.test.id
            if name == 'n_l' and any(isinstance(s,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='pl' for t in s.targets) for s in n.body):
                blocks['lone'] = [s for s in n.body if isinstance(s,ast.Assign) and any((isinstance(t,ast.Name) and t.id=='pl') or (isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='u') for t in s.targets)]
            if name == 'n_h' and any(isinstance(s,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ph' for t in s.targets) for s in n.body):
                blocks['hill'] = [s for s in n.body if isinstance(s,ast.Assign) and any((isinstance(t,ast.Name) and t.id=='ph') or (isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='u') for t in s.targets)]
        if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id == 'mask' and isinstance(n.iter,ast.Tuple):
            if [v.id if isinstance(v,ast.Name) else None for v in n.iter.elts] == ['rng_c','lone_c','hill_c']:
                blocks['start'] = n.body[-3:]
    if set(blocks) != {'lone','hill','start'}:
        raise ValueError('Stage C source structure changed')
    return {key: compile(ast.Module(body=value,type_ignores=[]), str(path), 'exec') for key,value in blocks.items()}


def worker(report):
    cfg = load_json(PROFILE)
    paths = {}
    for key,row in cfg['inputs'].items():
        paths[key] = ROOT/row['path']
        if file_identity(paths[key])['sha256'] != row['sha256']:
            raise ValueError('Input identity mismatch: '+key)
    receipt = load_json(paths['verification'])
    if not receipt['passed'] or not all(c['passed'] for c in receipt['result']['checks']):
        raise ValueError('Context has not passed verification')
    context = load_json(paths['context'])
    windows = context['windows']
    aux = reader.member_crops(paths['aux'], 'protect', [w['bbox'] for w in windows])
    blocks = extract_source_blocks(paths['producer'])
    checks = []; rows = []
    def check(name,value):checks.append(dict(check=name,passed=bool(value)))
    for win,protect_bits in zip(windows,aux):
        payload = ROOT/win['payload']['path']
        if file_identity(payload)['sha256'] != win['payload']['sha256']:
            raise ValueError('Context window changed')
        with np.load(payload,allow_pickle=False) as f:
            a = {k:f[k] for k in f.files}
        cls,z13,ref,lid = (a[k] for k in ('cls','z13','reference','lake_id'))
        protect = ((protect_bits & np.uint8(0xBF)) > 0) | np.isin(cls,(0,1,2,3)) | (lid > 0)
        u = np.zeros(cls.shape,np.float32); zs = ref.copy()
        base = np.full(cls.shape,np.nan,np.float32); top = base.copy()
        ceiling = np.full(cls.shape,np.inf,np.float32)
        deltas = []
        for kind,code in (('lone_stamp',5),('hill_stamp',6)):
            mask = cls == code; lab = a[kind+'_label']
            stats = context['components'][kind]
            lo = np.zeros(stats['n_components']+1,np.float32)
            hi = lo.copy(); peaks = np.zeros_like(lo,dtype=np.float32)
            for row in stats['records']:
                lo[row['label']] = row['z13_min']; hi[row['label']] = row['z13_max']; peaks[row['label']] = row['reference_max']
            scope = dict(np=np,z13=z13,u=u,lo_l=lo,hi_l=hi,lab_l=lab,lone_c=mask,
                         lo_h=lo,hi_h=hi,lab_h=lab,hill_c=mask)
            exec(blocks['lone' if code==5 else 'hill'],scope)
            base[mask] = lo[lab[mask]].astype(np.float32)
            top[mask] = peaks[lab[mask]]
            ceiling[mask] = peaks[lab[mask]] if code == 5 else ref[mask]+100.0
            scope = dict(np=np,z13=z13,zs=zs,lo=lo,lab=lab,mask=mask,protect=protect,noise5=np.zeros_like(zs))
            exec(blocks['start'],scope)
            p = np.clip((z13[mask]-lo[lab[mask]])/np.maximum(hi[lab[mask]]-lo[lab[mask]],1),0,1)
            expected = .15+.85*p**1.5 if code==5 else .3*(.15+.85*p)
            check(win['id']+'_'+kind+'_source_u', np.array_equal(u[mask],expected.astype(np.float32)))
            for label in np.unique(lab[mask]):
                m = mask & (lab == label)
                # Quantify what would go wrong if the cropped stamp were used
                # to recompute its own base/peak normalisation.
                deltas.append(dict(kind=kind,label=int(label),window_cells=int(m.sum()),
                    global_cells=next(r['px'] for r in stats['records'] if r['label']==label),
                    crop_min_m=float(z13[m].min()),global_min_m=float(lo[label]),
                    crop_max_m=float(z13[m].max()),global_max_m=float(hi[label]),
                    crop_reference_max_m=float(ref[m].max()),global_reference_max_m=float(peaks[label])))
        stamps = np.isin(cls,(5,6))
        check(win['id']+'_no_unimplemented_range_stamp', not np.any(cls==4))
        check(win['id']+'_protected_start_preserved', np.array_equal(zs[protect],ref[protect]))
        expected_start = (base+.12*(z13-base)).astype(np.float32)
        check(win['id']+'_initial_source_start',np.array_equal(zs[stamps & ~protect],expected_start[stamps & ~protect]))
        check(win['id']+'_outside_stamps_preserved',np.array_equal(zs[~stamps],ref[~stamps]))
        target = report.with_name(win['id']+'_initial_stamps.npz')
        with target.open('xb') as f:
            np.savez_compressed(f, native_bbox=a['native_bbox'],cls=cls,source_protect=protect,
                stamp_base_m=base,stamp_peak_m=top,u_before_fabric=u,
                z_start_before_noise=zs,ceiling_before_uplands=ceiling)
        rows.append(dict(id=win['id'],bbox=win['bbox'],stamps=deltas,
            payload=dict(path=target.relative_to(ROOT).as_posix(),**file_identity(target))))
    for key,row in cfg['inputs'].items():
        check('unchanged_'+key,file_identity(paths[key])['sha256']==row['sha256'])
    out = report.with_name('CARRAND_INITIAL_STAMPS_v2.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=rows,checks=checks,
        runnable_uplift_field=False,terrain_adopted=False,
        scope='Fresh C26 lone/hill uplift and deterministic start terms, using full-sheet component reductions. Seed/fabric noise and later source passes are deliberately absent; never pass these prefix terms to Stage D.',
        next=['Complete bounded region/province/family support and globally normalized noise',
              'Evaluate remaining C26 passes before source carry, then recalibrate fresh ownership and carry shore floors']))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,
        initial_stamps=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),fresh_stage_c_complete=False))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker,
        extra_sources=(Path(reader.__file__),Path(inventory.__file__))))
