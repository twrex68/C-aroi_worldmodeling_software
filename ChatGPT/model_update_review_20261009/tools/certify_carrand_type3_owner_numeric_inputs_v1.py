"""Fingerprint exact numerical inputs behind a verified type-3 owner run.

This certifies an input set for later equality checks. It does not restamp a
checkpoint or assert that the current full-sheet driver has been run.
"""
import hashlib
import json

import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def fingerprint(name, value):
    array = np.ascontiguousarray(value)
    h = hashlib.sha256()
    h.update(name.encode('utf-8'))
    h.update(str(array.dtype).encode('ascii'))
    h.update(json.dumps(array.shape).encode('ascii'))
    h.update(array.tobytes())
    return dict(dtype=str(array.dtype), shape=list(array.shape), sha256=h.hexdigest())


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    prep = load_json(bound(cfg['inputs']['pre_growth']))
    tile = load_json(bound(cfg['inputs']['tile_context']))
    pilot = load_json(bound(cfg['inputs']['pilot']))
    verified = load_json(bound(cfg['inputs']['pilot_verified']))
    assert all(r['passed'] for r in (prep, tile, pilot, verified))
    ti=int(cfg['selection']['tile_id'])
    assert pilot['tile'] == ti and pilot['group_ids']==cfg['selection']['group_ids']
    assert verified['checked_growth_cells'] == tile['counts']['final_domain']
    assert verified['owner_only_native_stitch_exact']
    assert pilot['checkpoint']['sha256'] == file_identity(bound(pilot['checkpoint']))['sha256']
    args = load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    def option(name):
        return args[args.index(name)+1]
    assert int(option('--upland-steps')) == 300
    assert int(option('--max-steps')) == 600
    assert option('--iso-mode') == 'fine'
    assert '--routing' not in args and '--erod-bands' not in args
    assert pilot['meta']['steps'] == 300 and pilot['meta']['no_stop']
    assert pilot['meta']['bbox'] == tile['native_bbox']
    with np.load(bound(prep['payload']), allow_pickle=False) as p, \
         np.load(bound(tile['payload']), allow_pickle=False) as s, \
         np.load(bound(pilot['checkpoint']), allow_pickle=False) as c:
        owner = p['final_domain']
        assert np.array_equal(owner,s['final_domain']) and int(owner.sum()) == tile['counts']['final_domain']
        assert not s['saral_design_fixed'].any()
        assert not s['carrand_selected_water'].any()
        assert not s['canyon_trunk'].any()
        assert np.array_equal(c['bbox'],p['native_bbox'])
        assert json.loads(str(c['meta'])) == pilot['meta']
        operands = {
            'own':owner,
            'zs':p['z_start'],
            'km':p['k_mult'],
            'dmf':p['d_mult'],
            'u':p['u_shape'],
            'accf':p['acc_crit_km2'],
            'outl':s['driver_outlets'].astype(bool),
            'cls':s['legacy_cls'],
            'ulm':owner,
            'saral_fixed':s['saral_design_fixed'].astype(bool),
            'saral_wet':s['carrand_selected_water'].astype(bool),
            'saral_target':s['z_start'].astype(np.float32),
        }
        # In v48, tile_steps selects the 300-step path when the transient
        # clock covers at least 90% of owner cells. This complete group is 100%.
        assert np.all(s['upl_type'][owner] == 3)
        assert np.array_equal(operands['ulm'],owner)
        rows = {name:fingerprint(name,array) for name,array in operands.items()}
        numeric = dict(kalp=float(option('--kalp')),D=float(option('--D')),
                       u0=float(option('--u0')),acc_scale=float(option('--acc-scale')),
                       dt=float(option('--dt')),max_steps=600,n_steps=300,
                       upl_scale=2.0,no_stop=True,routing='d8',iso_mode='fine',
                       tile=ti,bbox=tile['native_bbox'],n_groups=len(tile['group_ids']))
        h = hashlib.sha256()
        h.update(json.dumps(numeric,sort_keys=True,separators=(',',':')).encode('utf-8'))
        for name in sorted(rows):
            h.update(name.encode('ascii'))
            h.update(rows[name]['sha256'].encode('ascii'))
        content_digest = h.hexdigest()
        checkpoint = fingerprint('native_checkpoint_z',c['z'])
    control = report.parent/f'CARRAND_TYPE3_OWNER_{ti:04d}_NUMERIC_INPUTS_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],numeric=numeric,
                                operand_fingerprints=rows,numeric_input_digest=content_digest,
                                checkpoint_z=checkpoint,
                                driver_source=cfg['inputs']['driver'],
                                later_reuse_condition='A production job must match every numeric scalar, geometry and operand fingerprint before using the saved checkpoint.',
                                production_signature_certified=False,
                                full_sheet_raw_assembled=False,
                                scope='Content identity certificate for one independently verified type-3 owner; no terrain or checkpoint changed.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
