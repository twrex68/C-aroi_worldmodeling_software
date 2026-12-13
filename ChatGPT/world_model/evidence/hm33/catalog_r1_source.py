"""Prove the entire new dry footprint disjoint from historical and current plain coverage."""
import csv
import os
from pathlib import Path

import numpy as np
from world_model.obligations import declared
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    proof=load_json(sorted(HERE.glob('readback_r*/out/READBACK.json'))[-1])
    this=load_json(store/proof['manifest'])
    packet=next(p for p in this['files'] if p.endswith('/terrain-and-drainage.npz'))
    assert file_identity(store/packet)==this['files'][packet]
    with np.load(store/packet) as f:
        coords=f['coords'];sea=f['marine'];ruled=f['ruled'];sub=f['subdivision']
    dry=coords[~sea];main=coords[ruled]
    declared.require_inside('lp',[*dry.min(axis=0).tolist(),*(dry.max(axis=0)+1).tolist()],root=root)
    by=proof['physical_blocks']
    baseline='releases/build-catalog-a95790a54787.json'
    summary=load_json(store/baseline)
    path=next(p for p in summary['files'] if p.endswith('/land-coverage.csv'))
    assert file_identity(store/path)==summary['files'][path]
    with (store/path).open(encoding='utf-8-sig',newline='') as src:
        rows={r['block']:r for r in csv.DictReader(src) if r['block'] in by}
    assert set(rows)==set(by)
    for block,row in rows.items():
        assert int(row['distinct_50m_dry_samples'])==0 and float(row['retained_dry_area_km2'])==0.
        assert int(row['retained_50m_tiles_or_parts'])==0
    projected={}
    for cohort in ('cj30/survey_r2','nj30/survey_r1','la33/survey_r1','ln33/survey_r1'):
        p=EV/cohort/'out/CONTACTS.json';plans=load_json(p)['contacts'];hits=0
        for r in plans:
            a,b,c,d=r.get('owner_box',r.get('owner'))
            hits+=int(np.sum((dry[:,0]>=a)&(dry[:,0]<c)&(dry[:,1]>=b)&(dry[:,1]<d)))
        assert hits==0
        projected[cohort]=dict(actual_dry_overlap=hits,owner_boxes=len(plans),source=file_identity(p))
    explicit={}
    for path in sorted((store/'releases').glob('*.json')):
        if not path.name.startswith(('plain-interior-la33','plain-interior-ln33','plain-exterior-ln33','coastal-plain-',
                'coastal-catchments-','inland-plain-42-19-','northeastern-river-dry-banks')):
            continue
        data=load_json(path)['summary']
        named=data.get('dry_samples_by_block',data.get('by_block_dry',{}))
        if named:
            conflict={k:v for k,v in named.items() if k in by and v}
            assert not conflict
            explicit[path.name]=dict(overlap=conflict,identity=file_identity(path))
    with np.load(HERE/'survey_r1/out/35-65.npz') as f:
        y,x=(dry-f['bbox'][:2]).T
        assert not f['previous'][y,x].any() and not f['protected_basin'][y,x].any()
    cut=load_json(EV/'dl29/census_r1/out/TILES.json')['northern_reservation_native_row']
    assert (dry[:,0]>=cut).all()
    river=load_json(EV/'wb33/readback_r2/out/CHECK.json')['by_block_dry']
    assert set(river).isdisjoint(by)
    assert sum(b['samples'] for b in by.values())==proof['dry_verified']==len(dry)*np.prod(sub)
    assert abs(sum(b['km2'] for b in by.values())-proof['all_dry_km2'])<1.e-6
    write(args.out/'CHECK.json',dict(status='PASS',supersedes_prior_hill_revisions=True,registry=declared.record()['registry_sha256'],
          release=proof['manifest'],independent_readback=file_identity(sorted(HERE.glob('readback_r*/out/READBACK.json'))[-1]),
          baseline_catalog=baseline,verified_land_coverage_file=summary['files'][next(p for p in summary['files'] if p.endswith('/land-coverage.csv'))],
          dry_domain_native=len(dry),signed_hills_native=len(main),actual_fine_samples=proof['dry_verified'],
          actual_area_km2=proof['all_dry_km2'],signed_fine_samples=proof['ruled_points'],
          signed_area_km2=proof['ruled_km2'],unique_new_fine_samples=proof['dry_verified'],physical_blocks=by,
          old_fine_dry_in_any_of_these_eight_blocks=sum(int(v['distinct_50m_dry_samples']) for v in rows.values()),
          physical_block_checks={k:dict(old_tiles=int(v['retained_50m_tiles_or_parts']),old_dry=int(v['distinct_50m_dry_samples'])) for k,v in rows.items()},
          geographic_plain_checks=projected,additional_plain_rollups=explicit,prior_northeastern_banks_by_block=river,
          northern_reservation_southern_exclusive=cut,first_hill_native_row=int(dry[:,0].min()),
          old_owned_or_protected_native_overlap=0,concurrent_plain_owner_native_overlap=0))


if __name__=='__main__':
    dispatch(main)
