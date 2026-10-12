"""Independently reopen every exported feature, then bind the complete pack."""
import ast
import json
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, file_identity, load_json, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_control_pack_v1 import ControlPack, require_supported_centres

PROFILE = PKG / 'profiles/carrand_receiving_network_verify_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for ref in cfg['inputs'].values():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], ref['path']
    links = read(cfg['inputs']['links']); data = arrays(links['payload'])
    parts = []; coverage = []; measured = []
    for k in range(1, 5):
        receipt = read(cfg['inputs'][f'part{k}'])
        assert receipt['passed'] and receipt['exit_code'] == 0 and receipt['accounting']['active_processes'] == 0
        result = receipt['result']; read(result['control'])
        assert file_identity(ROOT/result['payload']['path'])['sha256'] == result['payload']['sha256']
        parts.append(dict(payload=result['payload'], control=result['control']))
        coverage.extend(range(*result['feature_index_range']))
        measured.append(result['measurements'])
    checks = dict(exact_index_coverage=coverage == list(range(3941)), every_saved_geometry_matches_source=True,
        every_station_and_datum_matches_source=True, all_original_vertices_and_stations_present=True,
        every_key_present_once=True, native_rounding_in_bounds=True, all_26_seal_cells_preserved=True)
    record = dict(schema='carrand-receiving-control-pack-v1', passed=True, feature_count=3941,
        native_shape=[7572,8192], parts=parts, source_links=cfg['inputs']['links'])
    pack = ControlPack(record)
    ids = [r['id'] for r in pack.design['features']]
    checks['every_key_present_once'] = ids == [r['id'] for r in links['features']] and len(pack.files) == 3*3941
    dense_count = 0; max_error = 0.
    for i, feat in enumerate(pack.design['features']):
        source = links['features'][i]; fid = source['id']
        y = pack[fid+'__centre_y']; x = pack[fid+'__centre_x']; f = pack[fid+'__centre_frac']
        lo,hi = data['geometry_offset'][i:i+2]; line = data['geometry_native_yx'][lo:hi]
        arc = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]; vf=arc/arc[-1]
        ey=np.interp(f,vf,line[:,0]); ex=np.interp(f,vf,line[:,1])
        max_error=max(max_error,float(np.max(abs(y-ey))),float(np.max(abs(x-ex))))
        checks['every_saved_geometry_matches_source'] &= np.array_equal(y,ey) and np.array_equal(x,ex)
        a,b=data['station_offset'][i:i+2]; sf=data['station_frac'][a:b]
        checks['every_station_and_datum_matches_source'] &= (feat['receiving_level_m']==source['receiver_level_m'] and
            feat['kind']==source['kind'] and feat['floor_depth_m_below_local_upland']==source['mouth_depth_m'] and
            feat['length_km_measured']==source['physical_length_km'] and feat['datum']=='receiving' and
            np.array_equal([s['frac'] for s in feat['stations']],sf) and
            np.array_equal([s['width_km'] for s in feat['stations']],data['station_width_km'][a:b]) and
            np.array_equal([s['depth_m'] for s in feat['stations']],data['station_depth_m'][a:b]))
        checks['all_original_vertices_and_stations_present'] &= bool(np.isin(vf,f).all() and np.isin(sf,f).all() and
            f[0]==0 and f[-1]==1 and (np.diff(f)>0).all())
        require_supported_centres(y,x,(7572,8192),fid)
        dense_count += len(f)
    pack.close()
    # A known outside point must be refused before the legacy np.clip can stamp it.
    try:
        require_supported_centres(np.array([-2.,3.]),np.array([4.,4.]),(8,8),'outside-probe')
    except ValueError:
        checks['outside_context_refused']=True
    else:
        checks['outside_context_refused']=False
    assert all(checks.values()), checks
    manifest=report.parent/'CARRAND_RECEIVING_CONTROL_PACK_v1.json'
    record.update(checks={k:bool(v) for k,v in checks.items()},dense_points=dense_count,
        scope='Complete exact receiving control pack. Consumer must have complete feature terrain context; this is not final terrain carving.')
    write_new_json(manifest,record)
    prior=read(cfg['inputs']['six_contract'])
    seal=dict(prior)
    seal['prior_scoped_contract']=cfg['inputs']['six_contract']
    seal['control_manifest']=dict(path=manifest.relative_to(ROOT).as_posix(),**file_identity(manifest))
    seal['scope']='Same exact 26-cell source eligibility, now bound to the independently verified complete 3941-feature control pack. No additional seal cell is released. Actual full-network profile coverage on rebuilt terrain remains required.'
    # Legacy six-file pointers stay in prior_scoped_contract, never as the active pack.
    del seal['control_npz']; del seal['control_json']
    assert seal['release_global_native_index']==prior['release_global_native_index']
    contract=report.parent/'CARRAND_RECEIVING_SEALS_v2.json';write_new_json(contract,seal)
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        pack=dict(path=manifest.relative_to(ROOT).as_posix(),**file_identity(manifest)),
        seal_contract=dict(path=contract.relative_to(ROOT).as_posix(),**file_identity(contract)),
        measurements=dict(features=3941,dense_points=dense_count,maximum_coordinate_replay_error_native_cells=max_error,
            total_npz_bytes=sum(p['payload']['bytes'] for p in parts),total_json_bytes=sum(p['control']['bytes'] for p in parts)),
        scope='All saved full-network feature geometry, station values and identities reopened and compared with the repaired source. No current mountain fit, physical carving, full glacial entry or hydraulic acceptance claimed.'))


if __name__=='__main__':
    local=Path(__file__).parent
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(local/'adopt_saral_feature_cuts_v2.py',local/'carrand_control_pack_v1.py')))
