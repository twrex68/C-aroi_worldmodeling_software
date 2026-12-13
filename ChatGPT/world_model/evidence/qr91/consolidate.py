"""Close the bounded recovery increment with honest quality and source states."""
import csv
import json
from pathlib import Path
from world_model.obligations import declared,epoch
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    store=Path('F:/LP-terrain');evidence=store/'ChatGPT/world_model/evidence';base=evidence/'qr91'
    registry=a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    adoption=load_json(base/'ADOPTION.json')
    assert file_identity(registry)==adoption['registry']
    assert len(load_json(registry)['obligations'])==434
    assert epoch.bridge()['current_registry_sha256']==adoption['registry']['sha256']
    with registry.with_suffix('.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==434 and rows[-1]['author_verbatim']=='proceed with plan'
    tests=evidence/'qs92/suite_r4/out/CONTRACT_TESTS.json'
    result=load_json(tests)
    assert result['passed'] and result['tests_run']==729 and not result['skipped']
    assert load_json(tests.parent/'SOURCE_READBACK.json')['unchanged']
    pin=lambda p:dict(path=str(p),**file_identity(p))
    families=dict(
        canyon_mesa=dict(status='HELD_INTERNAL_MORPHOLOGY_FAILURE',
            report=pin(a.root/'ChatGPT/world_model/evidence/cs94/REPORT.md'),
            readback=pin(evidence/'cs94/readback_r1/out/READBACK.json'),
            failure='Artificial head and wall geometry, envelope seams and a remaining sampled floor reversal. No F3 pass.'),
        sharp_alpine=dict(status='HELD_INTERNAL_MORPHOLOGY_AND_TRANSFER_FAILURE',
            report=pin(evidence/'as95/REPORT.md'),readback=pin(evidence/'as95/readback_r1/out/VERIFIED.json'),
            failure='Inflated faces, radial span banding, slot headwaters and several tributary rises. Crop transfer not exact.'),
        hill_plain=dict(status='STRUCTURAL_DEVELOPMENT_ONLY_NOT_REVIEW_READY',
            geometry=pin(evidence/'hs96/geometry_r1/out/HILL-GEOMETRY.png'),
            proof=pin(evidence/'hs96/build_r2/out/STRUCTURE.json'),
            failure='Continuous explicit hollow envelope and hill-to-plain grading exist, but fine hillslope form and a supported natural contact comparison remain open. Design grades are not saved-terrain drainage validation.'))
    # These completed source tasks must be read before claiming a final status.
    assert (evidence/'fc98/checkpoint/CHECKPOINT.json').exists()
    source_reports={}
    for roundid in ('fs97','fh99','fc98','fc99'):
        candidates=list((evidence/roundid).glob('close_r*/out/REPORT.md'))
        if roundid=='fc99':candidates=list((evidence/roundid).glob('close_r*/out/SCOPE-CORRECTION.md'))
        if not candidates:candidates=list((evidence/roundid).glob('REPORT.md'))
        if not candidates:
            local=a.root/('ChatGPT/world_model/evidence/'+roundid+'/REPORT.md')
            if local.exists():candidates=[local]
        assert candidates,roundid+' missing report'
        source_reports[roundid]=pin(candidates[-1])
    owners=[]
    roundids=('qr91','qs92','fr93','cs94','as95','hs96','fs97','fh99','fc98','fc99')
    for roundid in roundids:
        folder=evidence/roundid
        for job in load_json(folder/'CONTROL.json')['jobs']:
            if roundid=='qr91' and job['id']=='consolidate_r1':continue
            owner=load_json(folder/(job['id']+'_owner.result.json'))
            assert owner['accounting']['active_processes']==0,(roundid,job['id'])
            owners.append(dict(round=roundid,job=job['id'],state=owner['state'],exit_code=owner['exit_code'],
                seconds=owner['elapsed_seconds'],output_bytes=owner['logical_output_bytes']))
    summary=dict(status='M0_IMPLEMENTED_TESTED_M1_STRUCTURAL_TRIALS_HELD',
        authority=pin(base/'ADOPTION.json'),registry=file_identity(registry),registry_rows=434,
        all_prior_433_rulings_preserved=True,software=dict(report=pin(tests),tests=729,skips=0,
            scoped_sources_unchanged=True,meaning='Software verification, not morphology acceptance.'),
        three_briefs=pin(base/'BRIEFS.json'),failed_generic_probes=pin(base/'diagnose_r1/out/DIAGNOSIS.json'),
        rejected_asset_enforcement=pin(base/'rejections_r1/out/READBACK.json'),
        families=families,source_reports=source_reports,
        admitted_local_visual_use=pin(evidence/'fr93/admit_r1/out/LOCAL_VISUAL_ADMISSION.json'),
        source_limits='Two fixed Swiss profile views only. The Monument proposal has not been admitted as a main canyon floor: the inspected paths include small notches on broader flanks. No fine numerical ranges, source geometry transfer, rate calibration, absolute-height fusion or Earth seeds admitted. Existing source contracts and registered ranges survive.',
        approved_F3_unchanged=True,new_F3_acceptances=0,new_LP_world_cells=0,
        new_50m_production_tiles=0,real_attempts_used=0,author_review_layouts_used=0,
        first_three_family_author_review_ready=False,terrain_decisions_needed=[],
        next='Repair the coupled floor/wall/ridge or cap/bench/confluence geometry on a small native fixture before enlarging another specimen. Source collection is not a prerequisite to that mathematical consistency repair. Use the qualified visual comparison only within its scope; do not turn held locality leads into a new bank-completion gate. Validate saved native profiles and neighboring land together. No more global incision or envelope-parameter variants without a demonstrated structural correction.',
        all_finished_owners=owners,retention_cap_bytes=1000000000000)
    write_new_json(base/'SUMMARY.json',summary)
    report='''# Terrain recovery increment, 29 November 2026

The adopted plan is in execution. M0 software safeguards and the three landform briefs are implemented. The first structural trials do not meet the approved F3 standard and remain out of production. This increment added no LP world cells or production tiles. The reserved three-family author review has not been used.

## Rulings and reuse

The registry has 434 rows. The exact words “proceed with plan” are saved in JSON and CSV, and all 433 prior rows are preserved. The exact append chain carries the shape rejection, selected review format and plan adoption without rewriting earlier geometry or receipts. Provenance compatibility grants no shape acceptance. The approved FV32/F3 geometry remains the control case.

The publication boundary refuses known LV87 payloads and declared derivatives. New recovery inputs carry an explicit quality state and ancestry. A software pass or an accepted ancestor cannot accept a new surface. Twelve failed analytical payloads are also excluded by identity, origin and location. This is provenance enforcement, not a detector for transformed geometry whose ancestry has been omitted.

The final local suite passes 729 tests, zero skips, including the required solver import. The scoped code and policy identities are unchanged through that run. A preceding run correctly caught a missing profile-index entry; it is fixed and the failed evidence is retained. Two early rendering workers failed at startup because their inspect.py filename shadowed the standard library. Renaming the worker resolved that collision. These software results establish no landform realism.

## What the geometry tests established

The initial raster and irregular-mesh erosion probes both produced repeated rills without a suitable major-valley hierarchy. Changing the routing mesh did not solve the structural problem. Those probes were measured, rejected and stopped.

The subsequent canyon constructor separates cap, shared ledges, an outer scarp, receiving slope and unequal connected reaches. It is more identifiable as canyon country, but its heads and wall sections remain synthetic and one sampled spur still reverses grade. The alpine constructor separates ridges, saddles and troughs, but still shows inflated faces, radial span bands and slot-like heads. Several saved tributaries rise. Neither is eligible for propagation or author review.

The hill prototype has a connected hollow hierarchy and gradual receiving-plain transition. A continuous envelope calculation removed the nearest-branch jump. Its interfluves and fine hillslope detail remain preliminary. The chart-overlap and designed-stage checks are useful; they do not validate drainage of the saved raster or establish naturalness. Its oblique inspection explicitly uses eightfold vertical exaggeration to expose low relief.

These are analytical fixtures, not LP site bindings. The briefs preserve LP-1 and the Riftlands closure, R03’s east-facing alpine role, the exact partial hill-country footprint in 19/63, all raised-core relationships and every overlapping map ruling. Their provisional fixture heights and outlets cannot become world controls. Cargo passage, authored river systems, fixed lake stages and all fjord decisions remain required for actual waterway construction.

## References follow the demonstrated need

The retained 2 m Swiss witness tiles have zero eligible natural-bedrock cells for the proposed fine use. They were not repurposed as a ridge reference. Two different, fully supported sections were recovered from the original 10 m Swiss ground. Independent reading reproduced all 58 complete 50 m block means from 1,450 source samples. Their asymmetric hollow/interfluve/flank sequences are admitted as exactly two review-specific visual relative comparisons. They establish no numerical fine target, valley width, through-valley floor, error weight, erosion rate, source seed or broader bank grade.

The lower Hunter lead reproduces its original ground but does not demonstrate the required ordinary hill-to-natural-plain contact. Modified surfaces and finer works remain unresolved. It stays broad foothill context. Mapped alluvium is not a universal prerequisite for a natural plain. The bounded Monument Basin crop gives exact original-ground readback, but the traced points sit in small notches within broader flanks. A descending receiver path does not by itself establish a main channel floor or wall-to-wall section. The Canyonlands proposal is not admitted as that comparison. The independently checked fc99 correction narrows it to slope breaks and descending bedrock paths. Its original values remain evidence; no new bank-wide permission follows.

## Next work

Before expanding the three specimens, resolve one coherent landform neighborhood per family: floor, walls and adjoining ridge or cap must be solved together. A curve’s designed grade is insufficient when another wall envelope cuts underneath it. Test the actual saved floor, transverse profiles, confluence, crest neighborhood and chart transfer before adding local erosion or texture. These mathematical consistency repairs do not require another collection round. Do not turn held locality leads into a new bank-completion gate. Use the admitted source comparison only within its scope, and qualify additional local support only for an identified missing role.

The first author-facing review remains the agreed three contrasting families together, with F3 and appropriate real comparisons. It is not ready yet. No terrain clarification is needed from the author now. Specific attempt 27 and final sea-polygon holds survive; there is no new blanket permission request.
'''
    (base/'REPORT.md').write_text(report,encoding='utf-8')
    continuation='''# Continue LP recovery

Read SUMMARY.json and REPORT.md, then the exact family reports and source-use decisions they bind. M0 code is tested; no new morphology is accepted. All 434 registry rows and every existing terrain ruling survive. Approved FV32/F3 is unchanged. LV87 and the two failed generic probes must not be used as seeds or production terrain.

The three-family review is still owed. Canyon and alpine trials are held after the documented failed fixes. The hill scaffold is development only. Do not tune another broad incision, radial ridge envelope or independent wall sweep. First construct a consistent native floor/wall/ridge or cap/bench/confluence patch and prove saved-terrain grades and transverse anatomy together. This mathematical consistency repair does not need another collection round; held locality leads are not a bank-completion gate. Use admitted local reference support only within scope. Preserve original cores and raised-bed relationships. Site binding comes after analytical geometry works and carries all actual controls; fixture heights and chart edges have no authority.

Exactly two Swiss relative section views are admitted for the alpine review, with every numerical/transfer/seed hold intact. Consult final fs97/fh99/fc98 source reports. The hill natural-contact role is still unsupported by the inspected Hunter lead. Follow actual needs, not universal source counts or areas. One supported role does not qualify the whole family. Do not re-ask already answered terrain or cargo questions. No author terrain decision is currently needed.

All arrays remain on F:/LP-terrain within1TB. No installs without surfacing them. Use current registry lookup and full carried declarations before actual world work. All jobs stay gated/owned, native land50m,600s/4GiB per job; retain failures. The next actual review is three contrasting families with locator, scale, coordinates, legend, profiles and clear question; do not send these held engineering probes for approval.
'''
    (base/'CONTINUE.md').write_text(continuation,encoding='utf-8')
    currentpath=store/'restart/reference-work/CURRENT.json';current=load_json(currentpath)
    current.update(registry_sha256=adoption['registry']['sha256'],round='qr91',
        continuation=str(base/'CONTINUE.md'),carver_continuation=str(base/'CONTINUE.md'),
        latest_carver_progress=pin(base/'SUMMARY.json'),latest_recovery_report=pin(base/'REPORT.md'),
        last_carver_and_policy_verification=str(tests),
        first_three_family_review_ready=False,latest_candidate_propagation_allowed=False,
        terrain_production_paused=False,approved_F3_unchanged=True)
    current.setdefault('latest_source_review_records',{})['alpine_two_fixed_visual_sections']=summary['admitted_local_visual_use']
    currentpath.write_text(json.dumps(current,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    metadata=a.root/'ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json';production=load_json(metadata)
    production.update(registry_sha256=adoption['registry']['sha256'],carver_continuation=str(base/'CONTINUE.md'),
        latest_carver_progress=pin(base/'SUMMARY.json'))
    metadata.write_text(json.dumps(production,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    log=a.root/'AGENTS_LOG.md';old=log.read_bytes()
    entry='**29 November, recovery plan execution: M0 tested; first three structural trials held (qr91).** Author: "proceed with plan". Registry434, all433prior rows unchanged. Exact process append chain implemented; rejected LV87/recovery payload reuse refused; approvedFV32/F3 unchanged. Final required local suite729tests,zero skips. Canyon/alpine/hill analytical trials are not review-ready and added zero LP production cells. Two verified Swiss profile views admitted for fixed visual comparison only; numerical fine uses, floor, rates, transfer and seeds stay held. Three-family review unused; no terrain question now. Continue: F:/LP-terrain/ChatGPT/world_model/evidence/qr91/CONTINUE.md. Report and exact family/source evidence: qr91/SUMMARY.json and REPORT.md.\n\n'
    assert b'first three structural trials held (qr91)' not in old
    log.write_bytes(entry.encode('utf-8')+old)
    for roundid in ('qs92','fr93','cs94','hs96','fh99','qr91'):
        folder=evidence/roundid;checkpoint=folder/'checkpoint/CHECKPOINT.json'
        if checkpoint.exists():continue
        checkpoint.parent.mkdir(exist_ok=True)
        inventory={str(p.relative_to(folder)):file_identity(p) for p in folder.rglob('*')
            if p.is_file() and not p.is_relative_to(checkpoint.parent)
            and not (roundid=='qr91' and (p.is_relative_to(base/'consolidate_r1') or p.name.startswith('consolidate_r1')))}
        write_new_json(checkpoint,dict(status='CLOSED_WITH_EXPLICIT_QUALITY_AND_SOURCE_HOLDS',
            owners=[r for r in owners if r['round']==roundid],inventory=inventory,
            no_world_terrain_added=True,no_morphology_accepted=True,
            closing_integrator_owner_must_exit_successfully=roundid=='qr91'))
    write_new_json(a.out/'VERIFIED.json',dict(status='PASS_CURRENT_STATE_RULING_AND_OWNERS_READBACK',
        summary=pin(base/'SUMMARY.json'),report=pin(base/'REPORT.md'),registry=file_identity(registry),
        tests=729,skips=0,all_prior_rulings_preserved=True,new_LP_production_tiles=0,
        new_F3_acceptances=0,all_other_owners_stopped=True,terrain_decisions_needed=[]))
    print('Recovery increment consolidated. M0 tested, structural trials held, no new LP terrain accepted or installed.')


if __name__=='__main__':dispatch(main)
