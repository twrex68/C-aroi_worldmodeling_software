"""Apply only exact documented current-authority scopes to the audit catalog."""
import collections
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
MAIN=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
STORE=Path('F:/LP-terrain')


def key(path):return str(path).replace('\\','/').casefold()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    catalogpath=a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json';catalog=load_json(catalogpath)
    lakepath=a.root/'ChatGPT/world_model/profiles/lp_d109_water_and_high_plains_v1.json';lakes=load_json(lakepath)
    ledgerpath=a.root/'ChatGPT/world_model/obligations/records/out/LEDGER.json';ledger=load_json(ledgerpath)
    rules={key(STORE/catalog['approval']['path']):dict(currentness_state='EXACT_AUTHOR_APPROVED_F3_SAMPLE_DECLARED',
        currentness_reason=catalog['approval']['scope'],authority_metadata=str(catalogpath),
        authority_identity=file_identity(catalogpath),expected_payload_identity=catalog['approval']['identity'],
        v2_consistency='APPROVAL_IS_EXACT_SAMPLE_SCOPE; GLOBAL_V2_ALIAS_MAPPING_UNRESOLVED')}
    for name,lake in lakes['lakes'].items():
        payload=lake['bed_payload']
        rules[key(MAIN/payload['path'])]=dict(currentness_state='APPROVED_RELATIVE_LAKE_DEPTH_DATA_CURRENT_D109_BINDING',
            currentness_reason='Keep signed footprint and relative depths; current absolute bed is D109 lake surface minus depth. No finished hydraulics claim.',
            authority_metadata=str(lakepath),authority_identity=file_identity(lakepath),expected_payload_identity=payload,
            v2_consistency='CURRENT_AUTHOR_CONTROL_SCOPE; FULL_WORLD_V2_RECONCILIATION_UNRESOLVED')
    for name in ('districts_npz','partition'):
        item=ledger['inputs'][name]
        rules[key(MAIN/item['path'])]=dict(currentness_state='GEOGRAPHY_CONTROL_SOURCE_PINNED_IN_LP_LEDGER',
            currentness_reason='Geography-only author ruling; does not license relief or override later geographic amendments.',
            authority_metadata=str(ledgerpath),authority_identity=file_identity(ledgerpath),expected_payload_identity=item,
            v2_consistency='GEOGRAPHY_SOURCE_SCOPE; CONCEPTUAL_G9_V2_MAPPING_UNRESOLVED')
    pointer=load_json(BASE/'INVENTORY_CURRENT.json');roots={r['name']:Path(r['path']) for r in
        load_json(Path(pointer['directory'])/'CEAROI_PHYS_LOG_inventory-summary_v1.json')['roots']}
    counts=collections.Counter();states=collections.Counter();applied=[]
    output=a.out/'CEAROI_PHYS_LOG_dataset-currentness_v5.jsonl'
    with (BASE/'variants_r1/out/CEAROI_PHYS_LOG_dataset-currentness_v4.jsonl').open(encoding='utf-8') as source,output.open('w',encoding='utf-8') as dest:
        for line in source:
            row=json.loads(line);absolute=roots[row['root']]/row['path'];rule=rules.get(key(absolute))
            if rule:
                row.update(rule);row['audit_payload_hash_rechecked']=False;applied.append(str(absolute))
            counts[row['lineage_status']]+=1;states[row['currentness_state']]+=1
            dest.write(json.dumps(row,ensure_ascii=False)+'\n')
    summary=dict(dataset_records=sum(counts.values()),lineage_counts=dict(counts),currentness_counts=dict(states),
        exact_authority_overrides=rules,applied_paths=applied,cells_decoded=0,payloads_hashed=0,
        output=dict(path=str(output),**file_identity(output)),
        note='No blanket v2 consistency or author approval is inherited by ancestors, descendants, releases or matching filenames.')
    summ=a.out/'CEAROI_PHYS_LOG_lineage-current-summary_v1.json'
    summ.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(dataset_records=sum(counts.values()),currentness_counts=dict(states),overrides=len(applied))),flush=True)


if __name__=='__main__':dispatch(main)
