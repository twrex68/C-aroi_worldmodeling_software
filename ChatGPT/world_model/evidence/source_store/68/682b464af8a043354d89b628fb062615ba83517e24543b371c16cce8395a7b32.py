"""Preserve plateau-following terrain and its complete original 10 km operands."""
import ast
import hashlib
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from export_carrand_fit_fields_v2 import native_source


def original_setup(cfg):
    source = bound(cfg['inputs']['driver']).read_text(encoding='utf-8-sig')
    tree = ast.parse(source)
    env = {}
    nodes = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and 252 <= node.lineno < 400:
            names = [x.id for target in node.targets for x in ast.walk(target) if isinstance(x, ast.Name)]
            if names and all(x.isupper() for x in names) and not any(isinstance(x, (ast.Call, ast.Attribute, ast.Subscript)) for x in ast.walk(node.value)):
                nodes.append(node)
        if isinstance(node, ast.FunctionDef) and node.name in ('parse_hill_headroom_set', '_parse_ftp'):
            nodes.append(node)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<original fitting setup>', 'exec'), env)
    args = load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    def option(key):
        return args[args.index(key)+1]
    chain = bound(cfg['inputs']['medium_chain']).read_text(encoding='utf-8-sig')
    additions = [ast.literal_eval(n.value) for n in ast.walk(ast.parse(chain))
                 if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name) and n.target.id == 'd_args'
                 and isinstance(n.value, ast.List) and all(isinstance(x, ast.Constant) for x in n.value.elts)]
    assert ['--fit-texture-preserve', '--ftp-guard'] in additions
    assert 'if fj and s != "lp" and "--fjord-detail" not in d_args:' in chain
    flags = {key.replace('-', '_'): '--'+key in args for key in
             ('upland-peak-fit', 'plateau-hill-ceiling', 'plateau-hill-base-fit', 'pass-saddles', 'pass-ramp', 'lone-prominence')}
    assert all(flags.values()) and '--fjord-detail' not in args and '--small-cell-case' not in args
    constants = {key: env[key] for key in ('FJ_E_COMP', 'LONE_BG_KM', 'UPL_PEAK_K', 'UPL_SCALE_MAX',
                                         'UPL_FALLBACK_MODE', 'HH_KINDS', 'HH_MIN_PX', 'HH_SLOC_ITER')}
    return source, tree, env, dict(inherited_args=args, flags=flags, constants=constants,
        hill_headroom=env['parse_hill_headroom_set'](option('--hill-headroom')),
        fit_texture_preserve=env['_parse_ftp'](''), ftp_guard=True, fjord_detail=None, small_cell_case=None,
        inherited_chain_additions=['--fit-texture-preserve', '--ftp-guard'],
        runtime_note='Inherited argument list records numerical provenance only. Its legacy workers value is not execution authority; approved serial policy v4 governs every job.')


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    ack = load_json(bound(cfg['inputs']['boundary_ack']))
    assert ack['controller_pid'] == cfg['controller_pid'] and not ack['worker_active'] and ack['hold'] == cfg['inputs']['boundary_hold']
    membership = load_json(bound(cfg['inputs']['membership']))
    core = load_json(bound(cfg['inputs']['core_fields']))
    core_proof = load_json(bound(cfg['inputs']['core_verified']))
    assert core_proof['passed'] and core_proof['inputs']['candidate'] == cfg['inputs']['core_fields']
    support = load_json(bound(membership['inputs']['fit_support']))
    post = load_json(bound(support['inputs']['postpass']))
    with np.load(bound(post['payloads']['group']), allow_pickle=False) as f: global_groups = f['upl_group']
    h, w = global_groups.shape
    with np.load(bound(membership['payload']), allow_pickle=False) as f:
        core_ids = f['native_index']; excluded = f['excluded_source_index']; selected_groups = np.unique(f['source_group'])
    source, tree, constants, setup = original_setup(cfg)
    arrays = {}; rows = []; owned_global = np.zeros((h, w), bool); reports = []
    for row in membership['regions']:
        prep = load_json(bound(row['preparation'])); box = prep['native_bbox']; region = row['initial_region']
        src = native_source(load_json(bound(row['source'])), box, ('upl_type', 'cls'))
        with np.load(bound(prep['payloads']['secondary']), allow_pickle=False) as f:
            owned = f['owned']; transient = f['upl_tr']; protected = f['driver_protect']
            lm = owned & transient & (src['upl_type'] == 0)
            oy, ox = np.nonzero(owned); oid = (oy+box[0])*w+ox+box[2]
            assert not owned_global.ravel()[oid].any() and not protected[owned].any()
            owned_global.ravel()[oid] = True
            y, x = np.nonzero(lm); ids = (y+box[0])*w+x+box[2]
            presence = {key: key in f.files for key in ('phc_hills', 'phc_bgp', 'zs_fit')}
            assert presence['zs_fit']
            hills = f['phc_hills'][y, x] if presence['phc_hills'] else np.zeros(len(ids), bool)
            bg = f['phc_bgp'][y, x] if presence['phc_bgp'] else np.full(len(ids), np.nan, np.float64)
            assert not hills.any() or presence['phc_bgp']
            fields = dict(native_index=ids.astype(np.int64), initial_growth_region=np.full(len(ids), region, np.int16),
                source_class=src['cls'][y,x], plateau_hill=hills, plateau_background_m=bg,
                fit_reference_m=f['zs_fit'][y,x])
        with np.load(bound(prep['payloads']['primary']), allow_pickle=False) as f:
            fields.update(prepared_start_m=f['zs'][y,x], prepared_ceiling_m=f['ceil'][y,x])
        for key, values in fields.items(): arrays.setdefault(key, []).append(values)
        secondary = load_json(bound(prep['inputs']['secondary']))
        setup_report = secondary['reports']
        hh = setup_report.get('hh_rep')
        if hh is not None: assert hh['set'] == setup['hill_headroom']
        reports.append(dict(region=region, source=prep['inputs']['secondary'],
            region_kinds=(setup_report.get('rk_rep') or {}).get('regions', []), hill_groups=(hh or {}).get('hill_groups', [])))
        rows.append(dict(region=region, owned_cells=int(owned.sum()), follower_cells=len(ids),
            plateau_hill_cells=int(hills.sum()), native_bbox=box, preparation=row['preparation'], source=row['source'],
            optional_presence=presence, field_dtypes={key: value.dtype.str for key,value in fields.items()}))
    values = {key: np.concatenate(parts) for key,parts in arrays.items()}
    order = np.argsort(values['native_index'], kind='stable')
    values = {key: val[order] for key,val in values.items()}
    ids = values['native_index']; assert len(ids) and np.all(np.diff(ids)>0)
    assert not np.intersect1d(ids, core_ids).size and int(owned_global.sum()) == membership['total_owned_cells']
    # All other global group cells conservatively bound possible external U.
    actual_u = global_groups > 0; actual_u.ravel()[excluded] = False
    own_u = np.zeros((h,w), bool); own_u.ravel()[core_ids] = True
    follower_mask = np.zeros((h,w), bool); follower_mask.ravel()[ids] = True
    step = support['driver_native_step_km']; sigma = max(1., constants['LONE_BG_KM']/step); radius = int(4*sigma+.5)
    nearby = ndimage.maximum_filter(follower_mask, size=2*radius+1, mode='constant', cval=0)
    external = nearby & actual_u & ~own_u
    external_ids = np.flatnonzero(external); external_groups = np.unique(global_groups[external]).tolist()
    assert not len(external_ids), ('Additional complete fitting groups required for followers', external_groups)
    del nearby, external
    sg_nodes = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and any(isinstance(t,ast.Name) and t.id=='sg2' for t in n.targets)]
    ef_nodes = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and any(isinstance(t,ast.Name) and t.id=='efs' for t in n.targets)]
    assert len(sg_nodes)==len(ef_nodes)==1
    env = dict(np=np, ndimage=ndimage, step=step, LONE_BG_KM=constants['LONE_BG_KM'], wt_=actual_u.astype(np.float32))
    exec(compile(ast.Module(body=sg_nodes,type_ignores=[]), '<original follower scale>', 'exec'), env)
    denominator = ndimage.gaussian_filter(env['wt_'], env['sg2'])
    values['denominator'] = denominator.ravel()[ids].copy()
    del denominator
    for k in (1,2):
        field = np.zeros((h,w), np.float32)
        # Distinct per-cell probes exercise local variation, not just group constants.
        field.ravel()[core_ids] = (((core_ids * (7 if k==1 else 13)) % (257 if k==1 else 509)).astype(np.float64)-(128 if k==1 else 254))/(11 if k==1 else 17)
        field[actual_u & ~own_u] = 30000 if k==1 else -40000
        env['ef_'] = field
        exec(compile(ast.Module(body=ef_nodes,type_ignores=[]), '<original follower filter>', 'exec'), env)
        values['reference_probe_'+str(k)] = env['efs'].ravel()[ids].copy()
        del env['efs'], env['ef_'], field
    setup['hill_groups_in_selected_core'] = sorted(set(g for row in reports for g in row['hill_groups']) & set(selected_groups.tolist()))
    setup['prepared_region_reports'] = reports
    setup['selected_type_counts'] = {str(t): sum(g['cells'] for g in core['groups'] if g['types']==[t]) for t in (1,2,3,4)}
    setup['no_selected_type4_canyon_cells'] = setup['selected_type_counts']['4']==0
    setup['scope_note'] = 'Branch inputs are bound to original driver and inherited medium additions. This does not execute final fitting or prove other spatial operators.'
    payload = report.parent/'CARRAND_FIT_FOLLOWERS_v1.npz'
    with payload.open('xb') as stream: np.savez_compressed(stream, **values)
    checks = dict(all67_owned_preparations_scanned=len(rows)==67, every_owned_cell_unique=True,
        followers_disjoint_from_core=True, complete_follower_donor_groups=not external_groups,
        exact_original_follow_operator=True, all_follower_fields_retained=True,
        inherited_hill_settings_agree=True, medium_texture_and_guard_preserved=True,
        below_output_limit=payload.stat().st_size<220*1048576)
    destination = report.parent/'CARRAND_FIT_FOLLOWERS_v1.json'
    write_new_json(destination, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'],
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        fields={key:dict(dtype=val.dtype.str,cells=val.size) for key,val in values.items()},
        native_shape=[h,w], regions=rows, follower_cells=len(ids), plateau_hill_cells=int(values['plateau_hill'].sum()),
        zero_denominator_cells=int((values['denominator']<=1e-6).sum()), external_donor_groups=external_groups,
        sigma_pixels=sigma, kernel_radius_pixels=radius, setup=setup,
        original_filter_ast=ast.unparse(ef_nodes[0]), original_filter_sha256=hashlib.sha256(ast.dump(ef_nodes[0]).encode()).hexdigest(),
        whole_fits_complete=False,
        scope='Complete plateau-following inputs for the67 prepared growth regions, with exact original full-native10-km operator probes and complete core donor support. Original zero-weight fallback is retained. Probes are not real fit deltas. Full external follower coverage, stamp contacts, texture-filter context, remaining fits and terrain assembly are separate required work.'))
    write_new_json(report, dict(passed=all(checks.values()),control=dict(path=destination.relative_to(ROOT).as_posix(),**file_identity(destination))))
