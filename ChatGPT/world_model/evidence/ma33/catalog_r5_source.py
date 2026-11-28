"""Reconcile the approved LP production layers and distinct measured land area."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import tempfile
import traceback

from world_model.lp_production_store import checked_path, publish, store_lock
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent
PREVIOUS = 'restart/whole-LP/catalog-1401e5246d26/BUILD.json'


def scan(store):
    releases, products, summaries = {}, {}, {}
    # Take an atomic snapshot of committed manifests. Its payload paths are immutable.
    with store_lock(store/'.lp-writer.lock'):
        for path in sorted((store/'releases').glob('*.json')):
            if path.stem.startswith('build-catalog-'):
                continue
            doc = load_json(path)
            batch = doc['batch']
            assert path.stem == batch
            releases[batch] = dict(file=path.relative_to(store).as_posix(), **file_identity(path))
            summaries[batch] = doc['summary']
            for name, ident in doc['files'].items():
                if name in products:
                    assert products[name][0] == ident,(batch,name)
                else:
                    products[name] = (ident,batch)
    for name,(ident,_) in products.items():
        assert file_identity(checked_path(store,name)) == ident,name
    return releases,products,summaries


def write_csv(path,rows,columns):
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main(scratch,out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    spec=load_json(HERE/'CATALOG_SOURCES.json')
    records={name:load_json(EV/f) for name,f in spec.items()}
    reg,fj,river,ne=(records[key] for key in ['ruling','fjords','river_planforms','northeast_water'])
    inland=[records[key] for key in ('plain_interiors','meridional_plain_interiors') if key in records]
    # A tested drainage batch may still need visual corrections at its panel joins.
    land=dict(dry_samples_by_block={},dry_area_km2_by_block={},installed=0,dry_samples=0,dry_area_km2=0.,immutable_manifests={})
    for group in inland:
        assert group['status']=='CHECKED' and group['registry']==reg['registry_sha256']
        assert not (land['immutable_manifests'].keys() & group['immutable_manifests'].keys())
        land['immutable_manifests'].update(group['immutable_manifests'])
        for k in ('dry_samples_by_block','dry_area_km2_by_block'):
            for block,v in group[k].items():
                land[k][block]=land[k].get(block,0)+v
        for k in ('installed','dry_samples','dry_area_km2'):
            land[k]+=group[k]
    regsha=declared.record()['registry_sha256']
    assert regsha==reg['registry_sha256']==fj['registry']==river['registry']
    assert fj['status']==river['status']==ne['status']=='PASS'
    if 'fjord_native_outline' in records:
        outline=records['fjord_native_outline']
        assert outline['status']=='PASS' and outline['qualified']
        assert outline['changed_adjoining_ground']==0 and outline['missing_by_owner']['detailed_fjord_land']==0
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json')
    store=Path(policy['destination'])
    if 'fjord_native_outline' in records and outline['active']!=fj['vrt']:
        previous=load_json(EV/'fa33/check_r6/out/CHECK.json')
        assert previous['vrt']==outline['active']
        def terrain_digests(report):
            manifest=load_json(store/report['release'])
            assert file_identity(store/report['queue'])==manifest['files'][report['queue']]
            return {tuple(s['tile']):s['identity'] for s in load_json(store/report['queue'])['completed']}
        checked=terrain_digests(previous)
        latest=terrain_digests(fj)
        assert all(latest.get(k)==v for k,v in checked.items())
        if 'full_observations' in fj:
            evidence_file=store/fj['full_observations']
            assert file_identity(evidence_file)==fj['full_observations_identity']
            detail=load_json(evidence_file)['sites']
        else:
            detail=fj['sites']
        assert {tuple(row['tile']) for row in detail} == set(latest)
        assert len(detail)==len(latest)==fj['plots'] and fj['all_tiles_verified']
        assert all(row['d110_missing']==0 and row['d110_source']=='8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736' for row in detail)
    base=load_json(store/PREVIOUS)
    releases,products,summaries=scan(store)
    for name,ident in base['releases'].items():
        assert ident==releases[name]
    assert all(p in products for p in (reg['registry'],fj['vrt'],fj['queue'],ne['vrt'],*(g['index'] for g in inland)))
    if 'northeast_river_banks' in records:
        bank=records['northeast_river_banks']
        assert bank['status']=='PASS' and bank['vrt'] in products and bank['all_dry_reach_installed_freshwater']
    physical={}
    if 'bank_ownership' in records:
        own=records['bank_ownership']
        assert own['status']=='PASS' and own['historical_overlap']==0
        assert not any(v['dry_fine_positions'] for v in own['current_plain_overlap'].values())
        assert own['dry_positions']==bank['land_points'] and own['contributing_dry_by_block']==bank['by_block_dry']
        for block,number in own['contributing_dry_by_block'].items():
            physical[block]=(number,own['contributing_area_km2_by_block'][block],1)
    if 'hill_ownership' in records:
        own=records['hill_ownership']
        hill=records['ruled_hills']
        assert hill['status']==own['status']=='PASS' and hill['manifest']==own['release']
        assert hill['terrain'] in products and own['registry']==regsha
        assert own['old_fine_dry_in_any_of_these_eight_blocks']==own['concurrent_plain_owner_native_overlap']==0
        assert own['unique_new_fine_samples']==hill['dry_verified']
        assert not (physical.keys() & own['physical_blocks'].keys())
        for block,values in own['physical_blocks'].items():
            physical[block]=(values['samples'],values['km2'],1)
    with (store/base['land_coverage_table']).open(encoding='utf-8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    prior=base['fine_land_coverage']
    assert len(rows)==len({r['block'] for r in rows})==3849
    parts={}
    for manifest in land['immutable_manifests']:
        name=Path(manifest).stem
        assert file_identity(store/'releases'/manifest)==land['immutable_manifests'][manifest]
        if name not in summaries:
            raise ValueError(f'Missing installed plains release {manifest}')
        summary=summaries[name]
        for parcel in load_json(store/summary['catalog']):
            if parcel['tile'] in parts:
                raise ValueError('Duplicate 50 m plain parcel '+parcel['tile'])
            parts[parcel['tile']]=parcel
    assert len(parts)==land['installed']
    sample=0
    area=0.
    blocks=0
    for row in rows:
        block=row['block']
        new=[p for p in parts.values() if p['block']==block]
        cells=sum(p['dry_samples'] for p in new)
        km2=sum(p['dry_area_km2'] for p in new)
        assert cells==land['dry_samples_by_block'].get(block,0)
        assert abs(km2-land['dry_area_km2_by_block'].get(block,0.))<1e-6
        extra_samples,extra_area,extra_parts=physical.get(block,(0,0.,0))
        cells+=extra_samples
        km2+=extra_area
        row['retained_50m_tiles_or_parts']=int(row['retained_50m_tiles_or_parts'])+len(new)+extra_parts
        row['distinct_50m_dry_samples']=int(row['distinct_50m_dry_samples'])+cells
        row['retained_dry_area_km2']=float(row['retained_dry_area_km2'])+km2
        assert row['retained_dry_area_km2']<=float(row['native_dry_area_km2'])*1.01
        sample+=row['distinct_50m_dry_samples']
        area+=row['retained_dry_area_km2']
        blocks+=int(row['distinct_50m_dry_samples']>0)
    assert sample==prior['verified_50m_dry_samples']+land['dry_samples']+sum(v[0] for v in physical.values())
    assert abs(area-prior['fine_dry_area_km2']-land['dry_area_km2']-sum(v[1] for v in physical.values()))<1.e-5
    counts=dict(prior,verified_50m_dry_samples=sample,fine_dry_area_km2=area,
                blocks_with_constructed_dry_samples=blocks,dry_area_coverage_percent=100*area/prior['native_dry_area_km2'])
    evidence={name:file_identity(EV/f) for name,f in spec.items()}
    tag=hashlib.sha256(json.dumps([releases,evidence,file_identity(Path(__file__))],sort_keys=True).encode()).hexdigest()[:12]
    prefix='restart/whole-LP/catalog-'+tag+'/'
    features={key:{k:v for k,v in records[key].items() if k not in ('sites','holds','immutable_manifests','secondary_contacts','exact_intersections')}
              for key in records if key!='ruling'}
    doc=dict(base,schema='lp-build-catalog-v4',whole_lp_complete=False,previous_catalog=PREVIOUS,
             current_registry=reg['registry'],current_registry_sha256=regsha,production_detail_reference='D-126',
             releases=releases,build_summaries=summaries,land_coverage_table=prefix+'land-coverage.csv',products=prefix+'products.csv',
             verified_product_file_count=len(products),retained_input_bytes=sum(v[0]['bytes'] for v in products.values()),
             current_fjord_gis=fj['vrt'],current_fjord_terrain_release=fj['release'],
             fjord_visual_review='D-126. The FV32 subarea alone has author visual acceptance. Other constructed areas have their own measurements.',
             fjord_appearance_trial=Path(load_json(EV/'fv32/export_r1/out/PUBLISHED.json')['terrain']).relative_to(store).as_posix(),
             fine_land_coverage=counts, production_readbacks=features, evidence=evidence,
             new_release_names=sorted(set(releases)-set(base['releases'])),
             counted_land_scope='Distinct historical 50 m district land plus the footprint-checked new production in the cited readbacks. The polar fjord chart is accounted separately because its ground overlaps preceding chart versions.',
             visual_scope='FV32 is the authored reference. Previously installed hydraulic fixtures and historical coverage carry their original status. Superseded first-pass plain and hill files are excluded from new coverage. Later terrain remains subject to per-class visual and numerical review.',
             remaining='Unbuilt inland and island districts, remaining coastal and fjord joins, some river beds and banks, regional shelf and basins, and coupled terrain-hydrology-climate feedback.')
    with (EV.parent/'obligations/records/out/LEDGER.csv').open(encoding='utf-8-sig',newline='') as stream:
        districts = {r['instance']:(r['class'],r['class_name']) for r in csv.DictReader(stream)}
    assert len(districts)==105
    district_rows=[]
    for instance,(code,label) in [*districts.items(),('',('', 'Cells outside single-instance blocks'))]:
        group=[r for r in rows if (r['block_district'] or '')==instance]
        district_rows.append(dict(block_owner=instance,district_class=code,landform=label,native_blocks=len(group),
             native_land_km2=sum(float(r['native_dry_area_km2']) for r in group),
             verified_distinct_dry_samples=sum(int(r['distinct_50m_dry_samples']) for r in group),
             verified_dry_km2=sum(float(r['retained_dry_area_km2']) for r in group)))
    assert sum(v['verified_distinct_dry_samples'] for v in district_rows)==sample
    assert sum(v['native_blocks'] for v in district_rows)==3849
    doc['district_coverage_by_block_owner']=prefix+'district-coverage.csv'
    write_csv(scratch/'district-coverage.csv',district_rows,district_rows[0].keys())
    write_csv(scratch/'land-coverage.csv',rows,rows[0].keys())
    table=[dict(relative_file=name,product_group=name.split('/')[0],bytes=ident['bytes'],sha256=ident['sha256'],release=batch)
           for name,(ident,batch) in sorted(products.items())]
    write_csv(scratch/'products.csv',table,table[0].keys())
    index=scratch/'BUILD.json'
    index.write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    files={prefix+n:(scratch/n,file_identity(scratch/n)) for n in ['BUILD.json','products.csv','land-coverage.csv','district-coverage.csv']}
    pub=publish(store,'build-catalog-'+tag,files,dict(build_index=prefix+'BUILD.json',products=prefix+'products.csv',
                verified_products=len(products),registry=regsha),policy,scratch)
    assert all(file_identity(store/key)==value[1] for key,value in files.items())
    assert load_json(store/prefix/'BUILD.json')['fine_land_coverage']==counts
    (out/'CATALOG.json').write_text(json.dumps(dict(status='PASS',dry=counts,integrated=spec,
              input_products=len(products),index=prefix+'BUILD.json',external=pub),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('work','out'):p.add_argument('--'+arg,type=Path,required=True)
    a,_=p.parse_known_args()
    a.work.mkdir(parents=True,exist_ok=True)
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(dir=a.work) as temp:
            main(Path(temp),a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
