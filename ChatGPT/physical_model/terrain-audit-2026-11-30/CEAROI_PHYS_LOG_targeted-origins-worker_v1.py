"""Resolve inspected KT controls, exact owned workspaces and package fixtures."""
import collections
import csv
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')


def key(path):return str(path).replace('\\','/').rstrip('/').casefold()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    pointer=load_json(BASE/'INVENTORY_CURRENT.json');inv=Path(pointer['directory'])
    roots={r['name']:Path(r['path']) for r in load_json(inv/'CEAROI_PHYS_LOG_inventory-summary_v1.json')['roots']}
    with (BASE/'lineage_r1/out/CEAROI_PHYS_LOG_lineage-metadata-index_v1.json').open(encoding='utf-8') as stream:
        old_index=json.load(stream)
    starts={r['start_record'] for rows in old_index['execution_containers'].values() for r in rows.values()}
    workspaces=collections.defaultdict(list);errors=[]
    for path in starts:
        try:
            record=load_json(Path(path))
            if record.get('work'):
                workspaces[key(record['work'])].append(dict(start_record=path,start_identity=file_identity(Path(path)),
                    work=record['work'],out=record.get('out'),job_name=record.get('job_name')))
        except Exception as exc:errors.append(dict(path=path,operation='owner_work_metadata',error=str(exc)))
    packages={};package_sources=[]
    package_root=roots['PROJECT']/'ChatGPT/.python-packages'
    if package_root.is_dir():
        for dist in package_root.glob('*.dist-info'):
            record=dist/'RECORD'
            if not record.is_file():continue
            source=dict(path=str(record),identity=file_identity(record));package_sources.append(source)
            with record.open(encoding='utf-8',newline='') as stream:
                for entry in csv.reader(stream):
                    if len(entry)>=3:packages[key(package_root/entry[0])]=dict(distribution_record=source,recorded_hash=entry[1],bytes=entry[2])
    controls=[];counts=collections.Counter();current=collections.Counter();groups=collections.defaultdict(lambda:dict(count=0,remaining=0,representatives=[]))
    output=a.out/'CEAROI_PHYS_LOG_dataset-currentness_v3.jsonl'
    kt='v3_new_world/modeling/intermediates/_work_s13_kt_recarve/run_v1/pairs/'
    with (BASE/'metadata_r3/out/CEAROI_PHYS_LOG_dataset-currentness_v2.jsonl').open(encoding='utf-8') as source,output.open('w',encoding='utf-8') as dest:
        for line in source:
            row=json.loads(line);path=roots[row['root']]/row['path']
            if row['lineage_status']=='UNRESOLVED_LINEAGE' and row['root']=='PROJECT' and row['path'].startswith(kt):
                result=path.parent.parent/'results'/ (path.stem+'.json')
                try:
                    receipt=load_json(result);command=receipt['cmd'];control=command[command.index('--control')+1]
                    companion=load_json(path.with_suffix('.json'))
                    if key(control)==key(path) and receipt['feature_id']==path.stem and companion['features'][0]['id']==path.stem:
                        index=len(controls);controls.append(dict(dataset=str(path),receipt=str(result),receipt_identity=file_identity(result),
                            companion=str(path.with_suffix('.json')),companion_identity=file_identity(path.with_suffix('.json')),
                            feature_id=receipt['feature_id'],ok=receipt.get('ok'),return_code=receipt.get('return_code'),
                            producer_command_script=next((t for t in command if str(t).endswith('.py')),None),
                            exact_control_argument=control,payload_hashed=False))
                        row['targeted_control_index']=index
                        row['lineage_status']='EXPLICIT_VECTOR_DERIVED_CONTROL_INPUT_EXECUTION; PAYLOAD_AND_HISTORICAL_WRITER_IDENTITY_OPEN'
                        row['data_role']='vector_derived_carving_control_input_not_dem'
                except Exception as exc:errors.append(dict(path=str(path),operation='KT_control_receipt',error=str(exc)))
            if row['lineage_status']=='UNRESOLVED_LINEAGE':
                parent=path.parent
                while key(parent)!=key(parent.parent):
                    if key(parent) in workspaces:
                        row['owned_workspace_start_records']=[r['start_record'] for r in workspaces[key(parent)]]
                        row['owned_workspace_index_key']=key(parent)
                        row['lineage_status']='EXACT_OWNED_WORKSPACE_ASSET; INPUT_OR_OUTPUT_PROVENANCE_OPEN'
                        break
                    parent=parent.parent
            if key(path) in packages:
                row['distribution_membership']=packages[key(path)]
                row['data_role']='installed_runtime_distribution_data_or_test_fixture'
                row['lineage_status']='EXACT_RUNTIME_DISTRIBUTION_RECORD_MEMBERSHIP; PAYLOAD_HASH_NOT_RECHECKED'
                row['currentness_state']='NOT_APPLICABLE_RUNTIME_DISTRIBUTION_DATA'
                row['v2_consistency']='NOT_APPLICABLE_RUNTIME_DISTRIBUTION_DATA'
            counts[row['lineage_status']]+=1;current[row['currentness_state']]+=1
            group=groups[row['location_bucket_for_review']];group['count']+=1
            if row['lineage_status']=='UNRESOLVED_LINEAGE':
                group['remaining']+=1
                if len(group['representatives'])<4:group['representatives'].append(dict(root=row['root'],path=row['path']))
            dest.write(json.dumps(row,ensure_ascii=False)+'\n')
    evidence=a.out/'CEAROI_PHYS_LOG_targeted-origin-evidence_v1.json'
    evidence.write_text(json.dumps(dict(control_records=controls,workspaces=dict(workspaces),package_records=package_sources,
        errors=errors,cells_decoded=0,payloads_hashed=0),ensure_ascii=False)+'\n',encoding='utf-8')
    debt=a.out/'CEAROI_PHYS_LOG_lineage-remaining-groups_v2.json'
    debt.write_text(json.dumps(dict(groups=dict(sorted(groups.items(),key=lambda p:-p[1]['remaining']))),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    summary=dict(dataset_records=sum(counts.values()),lineage_counts=dict(counts),currentness_counts=dict(current),
        control_receipts=len(controls),workspaces=len(workspaces),distribution_records=len(package_sources),errors=errors,
        cells_decoded=0,payloads_hashed=0,outputs={p.name:dict(path=str(p),**file_identity(p)) for p in (output,evidence,debt)},
        note='Execution input references, workspace containment and distribution membership remain separate from output producer provenance or current terrain acceptance.')
    (a.out/'CEAROI_PHYS_LOG_targeted-origins-summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k not in {'outputs','errors'}}),flush=True)


if __name__=='__main__':dispatch(main)
