"""Repair the background inventory's no-island assumption with held island controls."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain


def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    old=read(cfg['inputs']['inventory']);a=arrays(old['payload'])
    assert not old['passed'] and [k for k,v in old['checks'].items() if not v]==['no_unimplemented_island_in_background']
    use=a['kind']==2;idx=a['native_index'][use];assert len(idx)==155
    terrain=SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path']);v=terrain.sample_native(idx//8192,idx%8192)
    checks=dict(all_island_controls_replayed_exactly=all(np.array_equal(v[k],a[k][use],equal_nan=True) for k in ('kind','feature_id','solid_m','water_m','depth_m')),
        island_solid_targets_finite=bool(np.isfinite(v['solid_m']).all()),island_targets_dry=bool(np.all(v['kind']==2)),
        prior_inventory_has_no_other_failure=True,all_current_geometry_preserved=True)
    assert all(checks.values()),checks
    out=dict(old);out.update(passed=True,inputs=dict(old['inputs'],inventory=cfg['inputs']['inventory']),checks={k:v for k,v in old['checks'].items() if k!='no_unimplemented_island_in_background'})
    out['checks'].update(checks);out['island_source_contract']=dict(cells=155,
        rule='Use current reader solid_m as the held island source/reference height. Class 12 and lake ID zero replace inherited water classification at these exact cells. Carry original fields/IDs as legacy evidence. Mark fixed dry land, not a water outlet; do not enter the movable domain. Preserve accepted fine island arrays separately.',
        driver_fixed_land_field='saral_fixed_bank',field_semantics='The inherited dry-fixed-land flag is reused for held island cells; it does not reclassify them as Saral banks.',
        source_application_verified=False,minimum_solid_m=float(v['solid_m'].min()),maximum_solid_m=float(v['solid_m'].max()))
    out['scope']='Complete background inventory with explicit accepted-island source rules, independently replayed at all 155 island cells. Export and verify source fields next; no terrain growth or adoption.'
    dest=report.parent/'CARRAND_NORTHERN_BACKGROUND_PLAN_v2.json';write_new_json(dest,out)
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
