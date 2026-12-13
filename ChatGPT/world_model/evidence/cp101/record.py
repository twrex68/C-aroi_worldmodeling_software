"""Preserve the coupled-repair and production-review instruction verbatim."""
import collections,csv,hashlib,io,json
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/cp101')
    folder=a.root/'ChatGPT/world_model/obligations'
    registry=folder/'REGISTRY.json';flat=folder/'REGISTRY.csv'
    raw=registry.read_bytes();csvraw=flat.read_bytes();old=json.loads(raw)
    assert len(old['obligations'])==434
    assert hashlib.sha256(raw).hexdigest()=='d6f4accef05b23d2aeb78c84a4da0896996ba7e7db7ad9f9a11d106bb28f33d3'
    (a.out/'REGISTRY-BEFORE.json').write_bytes(raw);(a.out/'REGISTRY-BEFORE.csv').write_bytes(csvraw)
    quote='Proceed with fixing the floors, walls and ridges together. We still need the three-family comparison at the approved F3 quality before expanding production.'
    relative='ChatGPT/world_model/obligations/records/COUPLED_SURFACE_REPAIR_2026-11-29.md'
    source=a.root/relative
    source.write_text('# Coupled surface repair and F3 review, 29 November 2026\n\n> '+quote+'\n\nThe author directs a joint floor, wall and ridge repair under the adopted recovery plan. The canyon/mesa, sharp-alpine and hill-to-plain comparison must reach the approved FV32/F3 standard before production expands. This preserves all terrain rulings, the source-use restrictions, cargo passage and existing approval states. It accepts no new terrain and drops no item from the recorded carry-over list.\n',encoding='utf-8')
    row=dict(obligation_id='OBL-20261129-COUPLED-SURFACE-F3-REVIEW',source_id='AUTHOR-20261129-COUPLED-SURFACE-F3-REVIEW',
        date='2026-11-29',sheets=['lp'],source_file=relative,source_line=3,
        place='LP coupled carver repair and first three-family comparison',
        decision='Repair floors, walls and ridges together. Preserve the three-family F3 comparison requirement before production expansion. No new geometry is accepted.',
        values=['joint floor/wall/ridge construction','three-family F3 comparison before production expansion'],
        author_verbatim=quote,status='CURRENT',status_reason='Explicit continuation and quality gate under the adopted plan; all specific rulings survive.',
        amended_by=None,carrier='STANDING_RULE',carrier_evidence=relative,
        locator=dict(type='bbox',yxyx=[0,0,7572,8192],note='LP engineering and production expansion scope; no geographic or height change.'),
        named_artifacts=[relative],cited_in_governing=['AUTHOR-20261129-COUPLED-SURFACE-F3-REVIEW'],
        preserves_specific_terrain_rulings=True)
    current=json.loads(raw);current['obligations'].append(row);rows=current['obligations']
    current['meta']['counts']=dict(status=dict(collections.Counter(r['status'] for r in rows)),
        carrier=dict(collections.Counter(r['carrier'] for r in rows if r['carrier'])),
        with_machine_locator=sum(bool(r['locator']) for r in rows),
        current_by_sheet=dict(collections.Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets'])))
    registry.write_bytes((json.dumps(current,indent=1,ensure_ascii=False)+'\n').replace('\n','\r\n').encode())
    header=next(csv.reader(io.StringIO(csvraw.decode())));line=io.StringIO(newline='')
    csv.DictWriter(line,fieldnames=header,extrasaction='ignore').writerow(dict(row,sheets=' '.join(row['sheets']),values='; '.join(row['values']),has_locator=True))
    flat.write_bytes(csvraw+line.getvalue().encode())
    assert load_json(registry)['obligations'][:-1]==old['obligations']
    with flat.open(encoding='utf-8',newline='') as f:csvrows=list(csv.DictReader(f))
    assert len(csvrows)==435 and csvrows[-1]['author_verbatim']==quote
    step=dict(previous_registry_sha256=hashlib.sha256(raw).hexdigest(),current_registry_sha256=file_identity(registry)['sha256'],
        prior_counts=old['meta']['counts'],prior_serialization=dict(indent=1,ensure_ascii=False,newline='\r\n',trailing_newline=True),
        row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        obligation_id=row['obligation_id'],source_file=relative,source_line=3,author_verbatim=quote,source_identity=file_identity(source))
    target=folder/'records/COUPLED_REGISTRY_APPEND_2026-11-29.json'
    write_new_json(target,dict(schema='exact-process-registry-append-chain-v1',steps=[step],
        purpose='Append-only process provenance; no terrain acceptance or source permission expansion.'))
    write_new_json(base/'AUTHORITY.json',dict(author_verbatim=quote,registry=file_identity(registry),rows=435,
        all_prior_434_rows_preserved=True,csv_verbatim_readback=True,append_record=dict(path=str(target),**file_identity(target)),
        production_expansion_held_until_three_family_F3_review=True,carry_over_dropped=[]))
    print('Coupled repair ruling saved verbatim, 435 rows, all prior 434 preserved.')


if __name__=='__main__':dispatch(main)
