"""Reconcile released dry ground against both earlier F coverage and the native census."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import traceback
from world_model.lp_production_store import checked_path
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EV=HERE.parent

def intersects(a,b):
    return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]

def run(out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    plan=load_json(HERE/'census_r1/out/TILES.json');sites={r['id']:r for r in plan['tiles']}
    old=load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes=[r['box'] for r in old['existing']]+[r['native_bbox'] for r in old['tiles']]
    boxes+= [load_json(EV/'ba28/plan_r2/out/FRAME.json')['box'],[2348,7123,2358,7132]]
    boxes+= [r['native_bbox'] for r in load_json(EV/'fb28/export_r1/out/PUBLISHED.json')['spatial_units']]
    for file in sorted((store/'releases').glob('coastal-catchments-*.json')):
        cat=load_json(file)['summary']['catalog'];boxes+=[r['native_bbox'] for r in load_json(store/cat)]
    rows=[];manifests=[];seen=set();area=Counter();samples=Counter();shores=Counter();totals=Counter()
    old_count=len(boxes)
    for file in sorted((store/'releases').glob('coastal-plain-frontage-*.json')):
        release=load_json(file);summary=release['summary']
        for name,identity in release['files'].items():assert file_identity(checked_path(store,name))==identity
        manifest= dict(name=file.name,identity=file_identity(file),tiles=summary['verified_tiles'],dry_samples=summary['dry_samples'],area_km2=summary['area_km2'])
        manifests.append(manifest)
        entries=load_json(store/summary['catalog'])
        assert len(entries)==manifest['tiles']
        for entry in entries:
            ident=entry['tile'];assert ident not in seen;seen.add(ident)
            site=sites[ident];box=site['native_bbox']
            declared.require_inside('lp',box,root=root)
            assert not any(intersects(box,b) for b in boxes) and entry['native_bbox']==box
            assert box[0]>=plan['northern_reservation_native_row']
            boxes.append(box);block=entry['block']
            area[block]+=entry['dry_area_km2'];samples[block]+=entry['dry_samples'];shores[entry['shore']]+=1
            for k in ('dry_samples','marine_stage_samples','seam_samples','panels','dry_area_km2'):totals[k]+=entry[k]
            rows.append(ident)
    held={};failed={}
    jobs=os.environ['LP_DL_FINAL_CHECKS'].split(',')
    for name in jobs:
        r=load_json(HERE/name/'out/READY.json')
        for t in r['rejected']:held[t['id']]=t
        for t in r['failures']:failed[t['id']]=t
    resolved=sorted((set(held)|set(failed))&seen)
    held={k:v for k,v in held.items() if k not in seen}
    failed={k:v for k,v in failed.items() if k not in seen}
    assert not set(held)&set(failed)
    assert set(sites)==seen|set(held)|set(failed)
    report=dict(status='PASS',native_candidates=len(sites),verified_tiles=len(seen),verified_blocks=len(area),
        by_coast=shores,totals=totals,held_for_shape=list(held.values()),unresolved_construction=list(failed.values()),
        prior_protected_boxes=old_count,all_footprints_disjoint=True,release_count=len(manifests),receipts=manifests,
        initial_shape_or_build_residuals_resolved=resolved,
        dry_samples_by_block=samples,dry_area_km2_by_block=area)
    (out/'VERIFIED.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
