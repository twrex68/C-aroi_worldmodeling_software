"""Preserve the coupled-repair and production-review instruction verbatim."""
import collections,csv,hashlib,io,json
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ph115')
    folder=a.root/'ChatGPT/world_model/obligations'
    registry=folder/'REGISTRY.json';flat=folder/'REGISTRY.csv'
    raw=registry.read_bytes();csvraw=flat.read_bytes();old=json.loads(raw)
    assert len(old['obligations'])==439
    assert hashlib.sha256(raw).hexdigest()=='9a8de7735ce8fda7bc161d4db2a24f64503ac6973080fd135eaec3bc8ee943fd'
    (a.out/'REGISTRY-BEFORE.json').write_bytes(raw);(a.out/'REGISTRY-BEFORE.csv').write_bytes(csvraw)
    quote='Fix the repetitive valley layouts and large dry-hollow fills. Keep working until all three families meet the approved F3 standard, rather than stopping at another diagnostic export. there is a single dendritic patter that seems to be the seed, the pattern remains untouched as the erosion progresses and creates odd aritficial flat structures. Read the following sources, and linked subsources and scientific references, on how erosion and terrain formation actually occurs to inform your process instead of creating random noise/seeds/dendritic structures then iterating on them unnaturally.'
    relative='ChatGPT/world_model/obligations/records/PROCESS_FORMATION_REBUILD_2026-11-29.md'
    source=a.root/relative
    source.write_text('# Science-grounded terrain formation and continuation, 29 November 2026\n\n> '+quote+'\n\nThe author directs reading the supplied erosion and geomorphology sources plus relevant subsources and primary references before replacing the frozen-pattern construction. Use evolving material, transport, climate and tectonic processes rather than a random surface or synthetic dendritic seed. Continue until the three actual terrain families meet F3; another diagnostic export is not completion. This supersedes the incidental fixed57-reach template, random height fields and dry-bed flood filling, not any authored terrain or source-use ruling. The canyon/mesa, sharp-alpine and hill-to-plain comparison must reach the approved FV32/F3 standard before production expands. This preserves all terrain rulings, the source-use restrictions, cargo passage and existing approval states. It accepts no new terrain and drops no item from the recorded carry-over list.\n',encoding='utf-8')
    row=dict(obligation_id='OBL-20261129-SCIENCE-GROUNDED-TERRAIN-EVOLUTION',source_id='AUTHOR-20261129-SCIENCE-GROUNDED-TERRAIN-EVOLUTION',
        date='2026-11-29',sheets=['lp'],source_file=relative,source_line=3,
        place='LP coupled carver repair and first three-family comparison',
        decision='Read the supplied and relevant linked scientific sources, replace fixed synthetic network/noise construction with physical evolving terrain processes, repair repetitive valleys and large dry fills, and continue all three families until F3 quality. Diagnostic export is not completion. All authored terrain and source-use rulings survive.',
        values=['science-grounded evolving drainage and terrain processes','no frozen synthetic dendritic seed or noise-height iteration','no large unaccounted dry fills','continue three-family actual terrain to approved F3, not diagnostic completion'],
        author_verbatim=quote,status='CURRENT',status_reason='Explicit continuation and quality gate under the adopted plan; all specific rulings survive.',
        amended_by=None,carrier='STANDING_RULE',carrier_evidence=relative,
        locator=dict(type='bbox',yxyx=[0,0,7572,8192],note='LP engineering and production expansion scope; no geographic or height change.'),
        named_artifacts=[relative],cited_in_governing=['AUTHOR-20261129-SCIENCE-GROUNDED-TERRAIN-EVOLUTION'],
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
    assert len(csvrows)==440 and csvrows[-1]['author_verbatim']==quote
    step=dict(previous_registry_sha256=hashlib.sha256(raw).hexdigest(),current_registry_sha256=file_identity(registry)['sha256'],
        prior_counts=old['meta']['counts'],prior_serialization=dict(indent=1,ensure_ascii=False,newline='\r\n',trailing_newline=True),
        row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        obligation_id=row['obligation_id'],source_file=relative,source_line=3,author_verbatim=quote,source_identity=file_identity(source))
    target=folder/'records/PROCESS_FORMATION_REGISTRY_APPEND_2026-11-29.json'
    write_new_json(target,dict(schema='exact-process-registry-append-chain-v1',steps=[step],
        purpose='Append-only process provenance; no terrain acceptance or source permission expansion.'))
    write_new_json(base/'AUTHORITY.json',dict(author_verbatim=quote,registry=file_identity(registry),rows=440,
        all_prior_439_rows_preserved=True,csv_verbatim_readback=True,append_record=dict(path=str(target),**file_identity(target)),
        production_expansion_held_until_three_family_F3_review=True,carry_over_dropped=['non-authored fixed57-reach template','random synthetic height fields','dry terrain flooding as drainage repair'],authored_rulings_dropped=[]))
    print('Coupled repair ruling saved verbatim, 440 rows, all prior 439 preserved.')


if __name__=='__main__':dispatch(main)
