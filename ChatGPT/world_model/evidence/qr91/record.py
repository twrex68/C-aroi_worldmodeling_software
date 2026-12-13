"""Record recovery execution authority and exact append-only provenance, no cells."""
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base = Path('F:/LP-terrain/ChatGPT/world_model/evidence/qr91')
    evidence = base.parent
    folder = a.root/'ChatGPT/world_model/obligations'
    registry, flat = folder/'REGISTRY.json', folder/'REGISTRY.csv'
    raw, csvraw = registry.read_bytes(), flat.read_bytes()
    previous = json.loads(raw)
    assert len(previous['obligations']) == 433
    assert file_identity(registry)['sha256'] == '526456ea59ea47fc056fda22c4bcdfde16262a4e5b235b617c7c98315292c0a1'
    (a.out/'REGISTRY-BEFORE.json').write_bytes(raw)
    (a.out/'REGISTRY-BEFORE.csv').write_bytes(csvraw)
    relative = 'ChatGPT/world_model/obligations/records/RECOVERY_PLAN_ADOPTION_2026-11-29.md'
    source = a.root/relative
    source.write_text('# Terrain recovery plan adoption, 29 November 2026\n\n> proceed with plan\n\nContext: the author adopts the recovery plan saved in F:/LP-terrain/ChatGPT/world_model/evidence/fp90/PLAN.md (SHA-256 670100a8407cfada51ed594a337bec4e3a97b6f50ff98ccf6e881c09801b59bd), following the selected three-family first review. Begin M0/M1. This is execution authority, not acceptance of new terrain or expanded source permissions. All specific terrain, navigation, reference-use, storage and held-attempt rulings survive.\n', encoding='utf-8')
    row = dict(obligation_id='OBL-20261129-RECOVERY-PLAN-ADOPTION',
        source_id='AUTHOR-20261129-RECOVERY-PLAN-ADOPTION', date='2026-11-29', sheets=['lp'],
        source_file=relative, source_line=3, place='LP district carver recovery',
        decision='Execute the fp90 recovery plan, beginning with M0/M1 and the confirmed three-family review. No new terrain acceptance or expansion of source-use permissions.',
        values=['fp90 recovery plan', 'M0/M1 execution', 'existing rulings preserved'],
        author_verbatim='proceed with plan', status='CURRENT',
        status_reason='Explicit adoption in the context of the immediately preceding recovery plan.',
        amended_by=None, carrier='STANDING_RULE', carrier_evidence=relative,
        locator=dict(type='bbox', yxyx=[0,0,7572,8192], note='Process authority; geographic controls unchanged.'),
        named_artifacts=[relative], cited_in_governing=['AUTHOR-20261129-RECOVERY-PLAN-ADOPTION'],
        preserves_specific_terrain_rulings=True)
    current = json.loads(raw)
    current['obligations'].append(row)
    rows = current['obligations']
    current['meta']['counts'] = dict(status=dict(collections.Counter(r['status'] for r in rows)),
        carrier=dict(collections.Counter(r['carrier'] for r in rows if r['carrier'])),
        with_machine_locator=sum(bool(r['locator']) for r in rows),
        current_by_sheet=dict(collections.Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets'])))
    registry.write_bytes((json.dumps(current, indent=1, ensure_ascii=False)+'\n').replace('\n','\r\n').encode())
    header = next(csv.reader(io.StringIO(csvraw.decode())))
    line = io.StringIO(newline='')
    csv.DictWriter(line, fieldnames=header, extrasaction='ignore').writerow(dict(row,
        sheets=' '.join(row['sheets']), values='; '.join(row['values']), has_locator=True))
    flat.write_bytes(csvraw+line.getvalue().encode())
    assert load_json(registry)['obligations'][:-1] == previous['obligations']
    with flat.open(encoding='utf-8', newline='') as f:
        csvrows = list(csv.DictReader(f))
    assert len(csvrows)==434 and csvrows[-1]['author_verbatim']=='proceed with plan'
    steps=[]
    rejection = load_json(evidence/'vq89/STATUS.json')
    review = load_json(evidence/'fp90/inventory_r1/out/REGISTRY-APPEND.json')
    specifications = [
        (rejection['registry_before']['sha256'], rejection['registry_after']['sha256'], rejection, rows[-3]),
        (review['previous_registry_sha256'], review['current_registry_sha256'], review, rows[-2]),
        (hashlib.sha256(raw).hexdigest(), file_identity(registry)['sha256'],
            dict(prior_counts=previous['meta']['counts'], prior_serialization=review['prior_serialization']), row)]
    for before, after, record, added in specifications:
        steps.append(dict(previous_registry_sha256=before, current_registry_sha256=after,
            prior_counts=record['prior_counts'], prior_serialization=record['prior_serialization'],
            row_sha256=hashlib.sha256(json.dumps(added,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
            obligation_id=added['obligation_id'], source_file=added['source_file'],
            source_line=added['source_line'], author_verbatim=added['author_verbatim'],
            source_identity=file_identity(a.root/added['source_file'])))
    chain = folder/'records/RECOVERY_REGISTRY_APPEND_CHAIN_2026-11-29.json'
    write_new_json(chain, dict(schema='exact-process-registry-append-chain-v1', steps=steps,
        purpose='Exact provenance compatibility only; never morphology acceptance or source-use expansion.'))
    write_new_json(base/'ADOPTION.json',dict(author_verbatim='proceed with plan', registry=file_identity(registry),
        rows=434, all_prior_433_rows_unchanged=True, CSV_verbatim_readback=True,
        plan=dict(path=str(evidence/'fp90/PLAN.md'), **file_identity(evidence/'fp90/PLAN.md')),
        append_chain=dict(path=str(chain), **file_identity(chain)), no_new_surface_accepted=True))
    print('Adoption saved verbatim; all prior 433 rows preserved; exact three-append chain recorded.')


if __name__=='__main__':
    dispatch(main)
