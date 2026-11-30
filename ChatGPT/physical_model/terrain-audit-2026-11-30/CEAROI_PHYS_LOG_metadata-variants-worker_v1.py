"""Resolve inspected metadata schema variants without numerical payload access."""
import collections
import csv
import json
import re
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')


def key(p):return str(p).replace('\\','/').rstrip('/').casefold()


def walk(value,field=''):
    if isinstance(value,dict):
        for name,item in value.items():
            if name in ('environment','env','controls'):continue
            if isinstance(item,str) and re.fullmatch('[a-fA-F0-9]{64}',item) and ('/' in name or '\\' in name):
                yield dict(path=name,sha256=item,kind='absolute_path_sha_dictionary',field=field+'.'+name)
            if name=='expected' and isinstance(item,str) and Path(item).is_absolute():
                yield dict(path=item,kind='validation_expected_fixture_reference',field=field+'.expected')
            yield from walk(item,field+'.'+name)
        connection=value.get('workspaceConnectionString','')
        if isinstance(connection,str) and connection.startswith('DATABASE=') and value.get('dataset'):
            yield dict(path=str(Path(connection[9:])/value['dataset']),kind='CIM_display_dataset_reference',field=field)
    elif isinstance(value,list):
        for i,item in enumerate(value):yield from walk(item,field+'['+str(i)+']')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    pointer=load_json(BASE/'INVENTORY_CURRENT.json');inv=Path(pointer['directory'])
    roots={r['name']:Path(r['path']) for r in load_json(inv/'CEAROI_PHYS_LOG_inventory-summary_v1.json')['roots']}
    rows=[];wanted={};parents=set()
    with (BASE/'targeted_r1/out/CEAROI_PHYS_LOG_dataset-currentness_v3.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row=json.loads(line);rows.append(row)
            if row['lineage_status']=='UNRESOLVED_LINEAGE':
                path=roots[row['root']]/row['path'];wanted[key(path)]=row;parent=path.parent
                for _ in range(4):parents.add(key(parent));parent=parent.parent
    candidates=[]
    with (inv/'CEAROI_PHYS_LOG_file-inventory_v1.csv').open(encoding='utf-8',newline='') as stream:
        for row in csv.DictReader(stream):
            if Path(row['path']).suffix.casefold() not in {'.json','.mapx'}:continue
            path=roots[row['root']]/row['path']
            if key(path.parent) in parents and int(row['bytes'])<=8*1024*1024:candidates.append(path)
    index=[];matches=collections.defaultdict(list);errors=[]
    for path in candidates:
        try:
            doc=load_json(path);found=[]
            for edge in walk(doc):
                if key(edge['path']) in wanted:found.append(edge)
            if path.name=='source_manifest.json' and isinstance(doc,dict) and isinstance(doc.get('sheets'),dict):
                for name,item in doc['sheets'].items():
                    if not isinstance(item,dict) or not item.get('root') or not item.get('source_sha256'):continue
                    outputroot=roots['PROJECT']/item['root']
                    for targetkey,target in wanted.items():
                        if targetkey.startswith(key(outputroot)+'/'):
                            found.append(dict(path=str(roots[target['root']]/target['path']),kind='authored_image_extraction_root_declaration',
                                field='sheets.'+name,source_image=item.get('source'),source_sha256=item['source_sha256'],
                                outputroot=str(outputroot),per_file_writer_identity='OPEN'))
            if found:
                idx=len(index);index.append(dict(path=str(path),identity=file_identity(path),edges=found))
                for edge in found:matches[key(edge['path'])].append(dict(metadata_index=idx,kind=edge['kind'],field=edge['field']))
        except Exception as exc:errors.append(dict(path=str(path),error=str(exc)))
    manifest=roots['PROJECT']/'reference/data-archive/v12/MANIFEST_v12_data.md'
    if manifest.is_file():
        text=manifest.read_text(encoding='utf-8')
        found=[]
        for name,size,md5 in re.findall(r'^\| `([^`]+)` \| ([\d,]+) \| ([a-f0-9]{32}) \|',text,re.M):
            target=manifest.parent/name
            if key(target) in wanted:
                found.append(dict(path=str(target),kind='historical_archive_md5_table',bytes=int(size.replace(',','')),md5=md5,
                    field='11 September v12 pipeline file table',payload_hashed=False))
        if found:
            idx=len(index);index.append(dict(path=str(manifest),identity=file_identity(manifest),edges=found))
            for edge in found:matches[key(edge['path'])].append(dict(metadata_index=idx,kind=edge['kind'],field=edge['field']))
    counts=collections.Counter();current=collections.Counter();groups=collections.defaultdict(lambda:dict(count=0,remaining=0,representatives=[]))
    output=a.out/'CEAROI_PHYS_LOG_dataset-currentness_v4.jsonl'
    with output.open('w',encoding='utf-8') as dest:
        for row in rows:
            refs=matches.get(key(roots[row['root']]/row['path']),[])
            if row['lineage_status']=='UNRESOLVED_LINEAGE' and refs:
                row['schema_variant_metadata_edges']=refs
                row['lineage_status']='EXPLICIT_METADATA_SCHEMA_VARIANT_REFERENCE; PRODUCER_AND_PAYLOAD_CLOSURE_OPEN'
            counts[row['lineage_status']]+=1;current[row['currentness_state']]+=1
            group=groups[row['location_bucket_for_review']];group['count']+=1
            if row['lineage_status']=='UNRESOLVED_LINEAGE':
                group['remaining']+=1
                if len(group['representatives'])<5:group['representatives'].append(dict(root=row['root'],path=row['path']))
            dest.write(json.dumps(row,ensure_ascii=False)+'\n')
    evidence=a.out/'CEAROI_PHYS_LOG_metadata-variant-evidence_v1.json'
    evidence.write_text(json.dumps(dict(records=index,errors=errors,cells_decoded=0,payloads_hashed=0),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    debt=a.out/'CEAROI_PHYS_LOG_lineage-remaining-groups_v3.json'
    debt.write_text(json.dumps(dict(groups=dict(sorted(groups.items(),key=lambda p:-p[1]['remaining']))),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(dataset_records=sum(counts.values()),lineage_counts=dict(counts),currentness_counts=dict(current),
        scanned_metadata=len(candidates),matched_metadata=len(index),errors=errors,cells_decoded=0,payloads_hashed=0,
        outputs={p.name:dict(path=str(p),**file_identity(p)) for p in (output,evidence,debt)},
        warning='This adds exact referenced relationships. It does not infer output producer, approval, byte equality or v2 consistency from a metadata filename.')
    (a.out/'CEAROI_PHYS_LOG_metadata-variants-summary_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'outputs','errors'}}),flush=True)


if __name__=='__main__':dispatch(main)
