"""Close the actual-terrain increment with visible F3 shortcomings preserved."""
import csv,json
from pathlib import Path
import rasterio
import numpy as np
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared,epoch
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.terrain_quality import require_reusable


def main(a):
    assert declared.record()['declaration']['no_world_region']
    store=Path('F:/LP-terrain');evidence=store/'ChatGPT/world_model/evidence';base=evidence/'tf111'
    pin=lambda p:dict(path=str(p),**file_identity(p))
    authority=load_json(base/'AUTHORITY.json');registry=a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    assert file_identity(registry)==authority['registry'] and len(load_json(registry)['obligations'])==439
    assert epoch.bridge()['current_registry_sha256']==authority['registry']['sha256']
    with registry.with_suffix('.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==439 and rows[-1]['author_verbatim']==authority['author_verbatim']
    tests=evidence/'tc114/suite_r1/out/CONTRACT_TESTS.json';test=load_json(tests)
    assert test['passed'] and not test['skipped'] and load_json(tests.parent/'SOURCE_READBACK.json')['unchanged']
    export=load_json(base/'export_r2/out/EXPORT.json')
    for output in export['outputs']:
        with np.load(output['source']['path']) as saved,rasterio.open(output['elevation']['path']) as ds:
            np.testing.assert_array_equal(ds.read(1)[::-1],saved['height_m'])
        require_reusable(output['terrain_quality'],'development_input')
        for purpose in ('qualification','production'):
            try:require_reusable(output['terrain_quality'],purpose)
            except ValueError:pass
            else:raise ValueError('Unaccepted comparison terrain passed a production boundary')
    audit=evidence/'va112/checkpoint/CHECKPOINT.json';assert audit.exists()
    owners=[]
    for roundid in ('tf111','tc114','va112'):
        folder=evidence/roundid
        for job in load_json(folder/'CONTROL.json')['jobs']:
            if roundid=='tf111' and job['id']=='close_r1':continue
            owner=load_json(folder/(job['id']+'_owner.result.json'))
            assert owner['accounting']['active_processes']==0,(roundid,job['id'])
            owners.append(dict(round=roundid,job=job['id'],state=owner['state'],exit_code=owner['exit_code'],
                seconds=owner['elapsed_seconds'],output_bytes=owner['logical_output_bytes']))
    report=f'''# Actual three-family terrain increment, 29 November 2026

Actual native50m elevation surfaces now exist for canyon/mesa, sharp alpine and hill-to-plain neighborhoods. Each was built at two physical extents. The final three full-context GeoTIFFs contain1,232,643 float64 heights, reopened bit for bit against the saved constructor arrays. Each family also has a ready RGB relief TIFF with stored overviews and statistics. These are local synthetic terrain comparison neighborhoods, not new LP production tiles.

The F3 requirement is not met yet. The comparison is diagnostic and no approval is requested for unfinished terrain. Repeated nearly parallel trunks and alternating branch bays remain prominent. Canyon ledges repeat around broad caps; alpine detail is much stronger but not sufficiently organized into continuous crest/flank/trough neighborhoods; hill relief remains too muted. Final dry-hollow grading still raises some terrain by up to177.16m,441.16m and56.89m respectively. Those large local changes remain material defects, even though every sampled required valley floor is now exact. Production expansion and the reserved F3 acceptance review remain held.

## What was repaired

The initial preformed massif plus Gaussian valley zones made straight lateral cuts, smooth facets and incised plains. Its exported runoff field was also a prior construction field, not final drainage. The alternative growth model developed repeated grid-oriented fingers and eroded below its fixed receiving interface. It routed all incoming runoff into one corner. A regression-corrected simultaneous erosion update removed a large erroneous old-bed veto, but did not resolve that structural failure. Those methods and all their failed outputs are retained for diagnosis, not candidate propagation. No further growth parameter loop was run.

The current construction reuses the existing F3 continuous bank union, subcell distance, coherent rock organization,230m grade averaging, convergent runoff and directional-rake treatment. A coordinate-defined hierarchy of57 continuous reaches precedes sampling. Floors, walls and adjoining interfluves are constructed together. Per-family widths and bowl profiles replace the shared flat marine-like floor. Coherent multiscale rock fields enter before the runoff calculation; no final height-noise layer or Earth source heights are pasted onto the result.

Independent inspection located a240.849m false floor lift on subordinate reach22. The original F3 helper only returned large-reach axis distance, so smaller required paths were omitted from the open corridor. All57 paths now enter the corridor and stage controls. The former failed point at(500,-450)m is345.3811628m instead of586.2255451m. All sampled subordinate reaches remain on their exact intended bowl profile. All97,574 valley-floor cells across both extents preserve their intended floor values. Every receiving contact now receives land runoff. No single-corner collapse remains in the final constructor.

All1,677,318 saved heights across the six final arrays have strict raw D8 drainage and independently reproduced final area/receipt fields. The process proxy is correctly named in cell units and remains distinct from final D8 square metres. All visible reaches are present at both extents. Shared cores reproduce closely, with small differences from physical context. These are two-extent and same-solve chart checks, not an interrupted-resume demonstration. Independent raster reading checks the actual north-up exported values and block/window reassembly. See the closed va112 audit and its exact numerical records.

## Rulings and tests

The author's instruction is saved verbatim in JSON and CSV, registry439, preserving all438prior rows. The immutable append chain is extended without rewriting older receipts. Approved FV32/F3 and all terrain, source-use, cargo passage, lake stage, raised-core, required river, divergent outlet, fjord and shelf decisions survive. No LP geographic or stage control was used as a provisional fixture value. No LP place was rebound, no source heights copied, no numerical reference range registered and no production attempt consumed. Attempt27 and final sea polygons stay held.

The required local suite passes{test['tests_run']}tests with zero skips and an available Clarabel solver. The tested source identities remain unchanged during that run. Tests include simultaneous channel deepening, strict erosion and the missing-subordinate-reach regression. This is software evidence, not F3 morphology acceptance. The final candidate is refused by the existing qualification and production quality boundary.

## Continue

Open export_r2/out/README.md for the real ArcGIS layers and the diagnostic THREE-FAMILY-COMPARISON.png. Use a blank local-coordinate map; these are not the world production mosaic. The supplied RGB layers avoid the earlier symbology ambiguity. Both real references and all source identities are retained. Boulder is the author-designated quality benchmark for applicable fronts and canyons, not an Earth seed or a substitute for every family-specific source role.

The next repair is the outer interfluve drainage and local dry-hollow outlets, with relief changes constrained and reported before final grading. Resolve the large dry fills and repetitive basin hierarchy before adding more texture or expanding any production. Preserve all57required reach stages throughout that work. Do not reuse failed growth or prior rejected targets as seeds. Do not convert software success, export readback or this diagnostic sheet into acceptance. No new author terrain clarification is needed; the quality requirement is clear.
'''
    (base/'REPORT.md').write_text(report,encoding='utf-8')
    local=a.root/'ChatGPT/world_model/evidence/tf111/REPORT.md';local.write_text(report,encoding='utf-8')
    summary=dict(status='ACTUAL_TERRAIN_EXPORTED_F3_RECOVERY_STILL_OPEN',registry=file_identity(registry),rows=439,
        authority=pin(base/'AUTHORITY.json'),all_prior_438_rows_preserved=True,
        final_constructor=pin(base/'continuous_r5/out/TERRAIN.json'),exports=pin(base/'export_r2/out/EXPORT.json'),
        comparison=pin(base/'export_r2/out/THREE-FAMILY-COMPARISON.png'),readme=pin(base/'export_r2/out/README.md'),
        independent_audit=pin(audit),audit_report=pin(evidence/'va112/REPORT.md'),report=pin(base/'REPORT.md'),
        software=dict(report=pin(tests),tests=test['tests_run'],skips=0),
        actual_native_elevation_cells_exported=1232643,saved_cells_across_two_extents=1677318,
        F3_qualified=False,three_family_F3_review_ready=False,diagnostic_comparison_available=True,
        new_LP_production_cells=0,production_expansion_held=True,approved_F3_unchanged=True,
        propagation_allowed=False,author_acceptance=False,terrain_decisions_needed=[],
        material_gaps=['large dry-hollow fills','repetitive drainage skeleton','family-specific broad form and hierarchy'],
        source_height_transfer=False,world_site_bindings=False,owners=owners,cap_bytes=1000000000000)
    write_new_json(base/'SUMMARY.json',summary)
    continuation='''# Continue actual terrain repair

Read SUMMARY.json, REPORT.md and the closed independent va112 audit. Real 50m elevations and ready relief TIFFs now exist in export_r2/out for all three families. They are diagnostic local-coordinate terrain neighborhoods, not production-ready LP bindings or accepted F3 terrain. Do not use the older tf111 preformed-massif or growth outputs, any rejected ad107/cd106 targets, LV87 or rejected qr91 terrain as seeds.

Use continuous_r5 as the exact latest construction record. Its57coordinate-defined reaches are all carried in the floor corridor, including role5twigs; all floor cells remain exact and native raw drainage is complete. Preserve this fix. Source geologic fields enter before runoff, not as final pasted texture. Keep process-area cell units distinct from final drainage square metres. Both extent cases and exact raster readback are evidence; interrupted resume has not been proved.

Still open: dry interfluves have large local final fills (up to441m in alpine), trunk/branch layout is too repetitive, and broad family form remains short of F3. Repair the neighborhood's outer drainage and divides before another relief polish. This is not permission for another whole-grid erosion parameter sweep. Use the precise failure locations and actual terrain profiles in va112. The first F3 acceptance comparison and all production expansion remain held. Author quality and terrain rulings are clear; no new terrain question is needed now.

Registry439, all earlier rulings preserved. Specific map bounds, raised original cores, four lake stages, cargo80x30ft opposing passage and>1km connector, mandatory organic mega-rivers, divergent outlets, revised fjord openings/dry F4 valley and shelf trajectories all survive. Attempt27 and final sea polygons stay held. Before actual LP geography or heights, run lookup and complete carried declarations, call require_inside before data load, and retain native50m or finer geometry. Source roles and fine-use limits do not expand. StorageF:/LP-terrain up to1TB, owned gated jobs600s/4GiB/4CPU, no installs without surfacing them.
'''
    (base/'CONTINUE.md').write_text(continuation,encoding='utf-8')
    currentpath=store/'restart/reference-work/CURRENT.json';current=load_json(currentpath)
    current.update(registry_sha256=authority['registry']['sha256'],round='tf111',
        continuation=str(base/'CONTINUE.md'),carver_continuation=str(base/'CONTINUE.md'),
        latest_carver_progress=pin(base/'SUMMARY.json'),latest_recovery_report=pin(base/'REPORT.md'),
        work_state='actual_three_family_DEMs_built_F3_repair_open',last_carver_and_policy_verification=str(tests),
        first_three_family_review_ready=False,diagnostic_three_family_comparison=summary['comparison'],
        latest_candidate_propagation_allowed=False,production_candidate_use_allowed=False,propagation_allowed=False,
        terrain_production_paused=False,production_expansion_held=True,approved_F3_unchanged=True,
        remaining_author_terrain_decisions=[],no_new_author_terrain_decision=True)
    currentpath.write_text(json.dumps(current,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    metadata=a.root/'ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json';production=load_json(metadata)
    production.update(registry_sha256=authority['registry']['sha256'],carver_continuation=str(base/'CONTINUE.md'),
        latest_carver_progress=pin(base/'SUMMARY.json'),production_expansion_held=True)
    metadata.write_text(json.dumps(production,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    log=a.root/'AGENTS_LOG.md';old=log.read_bytes()
    entry=('**29 November, actual three-family terrain exported; F3 quality still open (tf111).** '
        'Registry439 preserves all438prior rows. Two native extents/family produced actual elevations; '
        'three ArcGIS float64 DEMs and RGB relief export1,232,643cells exactly. All57reaches are preserved after '
        'fixing the omitted subordinate axes and240.849m false twig lift. Independent raw drainage and runoff '
        'pass1,677,318saved cells; large dry fills and repeated skeleton remain quality failures. '
        f'Full local suite{test["tests_run"]}tests,zero skips; no LP production expansion or new F3 acceptance. '
        'The comparison is diagnostic, not an approval request. Continue F:/LP-terrain/ChatGPT/world_model/evidence/tf111/CONTINUE.md.\n\n')
    assert b'actual three-family terrain exported' not in old
    log.write_bytes(entry.encode()+old)
    for roundid in ('tf111','tc114'):
        folder=evidence/roundid;checkpoint=folder/'checkpoint/CHECKPOINT.json';checkpoint.parent.mkdir(exist_ok=True)
        excluded=lambda p:roundid=='tf111' and (p.is_relative_to(base/'close_r1') or p.name.startswith('close_r1'))
        inventory={str(p.relative_to(folder)):file_identity(p) for p in folder.rglob('*')
            if p.is_file() and not p.is_relative_to(checkpoint.parent) and not excluded(p)}
        write_new_json(checkpoint,dict(status='CLOSED_ACTUAL_DEM_INCREMENT_WITH_F3_HOLDS',inventory=inventory,
            retained_bytes=sum(i['bytes'] for i in inventory.values()),owners=[r for r in owners if r['round']==roundid],
            all_failures_retained=True,no_production_expansion=True,no_morphology_accepted=True,
            closing_integrator_must_exit_successfully=roundid=='tf111'))
    write_new_json(a.out/'VERIFIED.json',dict(summary=pin(base/'SUMMARY.json'),rows=439,
        actual_elevation_readback=True,all_prior_rulings_preserved=True,software_tests=test['tests_run'],
        F3_qualified=False,production_expansion_held=True))
    print('Actual terrain exported and verified; F3 quality remains open, production held.')


if __name__=='__main__':dispatch(main)
