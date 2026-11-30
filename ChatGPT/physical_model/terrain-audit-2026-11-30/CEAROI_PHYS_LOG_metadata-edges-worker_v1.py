"""Find explicit metadata references for unresolved datasets, with no cell reads."""
import collections
import csv
import gzip
import io
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')


def key(path):
    return str(path).replace('\\','/').casefold()


def explicit_edges(value,field=''):
    if isinstance(value,dict):
        identity=value.get('identity',value)
        for pathfield in ('path','file'):
            if isinstance(value.get(pathfield),str):
                sha=identity.get('sha256') if isinstance(identity,dict) else None
                sha=sha or value.get('file_sha256')
                if isinstance(sha,str) and re.fullmatch('[a-fA-F0-9]{64}',sha):
                    yield dict(field=field,path=value[pathfield],sha256=sha,bytes=value.get('bytes'),kind='explicit_path_hash')
        for name,item in value.items():
            if name in ('environment','env','thread_env'):
                continue
            if isinstance(item,dict) and isinstance(name,str) and '/' in name and item.get('sha256'):
                yield dict(field=field+'.'+name,path=name,sha256=item['sha256'],bytes=item.get('bytes'),kind='path_key_hash')
            yield from explicit_edges(item,field+'.'+name)
    elif isinstance(value,list):
        for index,item in enumerate(value):
            yield from explicit_edges(item,field+'['+str(index)+']')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    pointer=load_json(BASE/'INVENTORY_CURRENT.json'); inv=Path(pointer['directory'])
    roots={r['name']:Path(r['path']) for r in load_json(inv/'CEAROI_PHYS_LOG_inventory-summary_v1.json')['roots']}
    prior=[]; wanted={}; parents=set()
    with (BASE/'continuation_r1/out/CEAROI_PHYS_LOG_dataset-currentness_v1.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row=json.loads(line); prior.append(row)
            if row['lineage_status']=='UNRESOLVED_LINEAGE':
                abs_path=roots[row['root']]/row['path']; wanted[key(abs_path)]=row
                parent=abs_path.parent
                for _ in range(3):
                    parents.add(key(parent)); parent=parent.parent
    candidates=[]
    with (inv/'CEAROI_PHYS_LOG_file-inventory_v1.csv').open(encoding='utf-8',newline='') as stream:
        for row in csv.DictReader(stream):
            if row['kind']!='record' or not row['path'].endswith('.json'):
                continue
            path=roots[row['root']]/row['path']
            if key(path.parent) in parents and not re.search(r'credential|secret|token|environment|package-lock',path.name,re.I):
                candidates.append((row,path))
    index=[]; edge_index=collections.defaultdict(list); errors=[]; deferred=[]; schemas=collections.Counter()
    candidate_count=len(candidates)
    cache=BASE/'metadata_r2/out/CEAROI_PHYS_LOG_explicit-metadata-edges_v1.json'
    cache_identity=None
    if cache.is_file():
        cache_identity=file_identity(cache)
        with cache.open(encoding='utf-8') as cached_stream:cached=json.load(cached_stream)
        index=cached['records'];errors=cached['errors'];deferred=cached['deferred'];schemas.update(cached['schemas'])
        for idx,record in enumerate(index):
            for edge in record['edges']:
                edge_index[key(edge['exact_dataset_path'])].append(dict(metadata_index=idx,kind=edge['kind'],field=edge['field']))
        candidates=[]
    for row,path in candidates:
        if int(row['bytes'])>8*1024*1024:
            deferred.append(dict(path=str(path),reason='metadata above 8 MiB bound')); continue
        try:
            doc=load_json(path)
            if not isinstance(doc,(dict,list)):
                continue
            schema=doc.get('schema',doc.get('schema_version','NO_SCHEMA')) if isinstance(doc,dict) else 'LIST'
            schemas[str(schema)]+=1
            if '.claude/worktrees/' in row['path']:
                checkout=roots[row['root']]/row['path'].split('v3_new_world/',1)[0] if 'v3_new_world/' in row['path'] else roots[row['root']]/'/'.join(row['path'].split('/')[:3])
            else:
                checkout=roots[row['root']]
            found=[]
            if isinstance(doc,dict) and str(doc.get('producer','')).startswith('archive_session_scratchpad') and doc.get('dest'):
                for entry in doc.get('entries',[]):
                    if entry.get('moved')!='ok':continue
                    prefix=key(Path(doc['dest'])/entry['name']).rstrip('/')
                    for targetkey in wanted:
                        if targetkey==prefix or targetkey.startswith(prefix+'/'):
                            target=roots[wanted[targetkey]['root']]/wanted[targetkey]['path']
                            relative=str(target).replace('\\','/')[len(str(doc['dest']).replace('\\','/').rstrip('/'))+1:]
                            found.append(dict(kind='explicit_archive_relocation_manifest',field='entries.'+entry['name'],
                                exact_dataset_path=str(target),original_path=str(Path(doc['source'])/relative),
                                purpose=entry.get('purpose'),payload_identity_verified=False))
            for edge in explicit_edges(doc):
                linked=Path(edge['path'])
                if linked.is_absolute():
                    possible=[linked]
                elif edge['path'].replace('\\','/').startswith(('v3_new_world/','ChatGPT/','Review/')):
                    possible=[checkout/linked]
                else:
                    # Tile indexes and local controls explicitly use paths relative to their manifest.
                    possible=[path.parent/linked,checkout/linked]
                for abs_path in possible:
                    target=wanted.get(key(abs_path))
                    if target and (edge['bytes'] is None or edge['bytes']==target['bytes']):
                        ref=dict(edge,exact_dataset_path=str(abs_path),payload_identity_verified=False)
                        found.append(ref)
            # Known KT harness schema: cmd explicitly names the exact control input.
            if isinstance(doc,dict) and doc.get('feature_id') and isinstance(doc.get('cmd'),list):
                command=doc['cmd']
                if '--control' in command:
                    control=command[command.index('--control')+1]
                    if key(control) in wanted:
                        found.append(dict(kind='per_feature_control_input_execution_reference',field='cmd.--control',
                            exact_dataset_path=control,feature_id=doc['feature_id'],return_code=doc.get('return_code'),
                            ok=doc.get('ok'),producer_command_script=next((t for t in command if str(t).endswith('.py')),None),
                            payload_identity_verified=False,source_writer_identity='historical harness contract inspected; immutable producer snapshot not established'))
            if found:
                rec=dict(metadata_path=str(path),identity=file_identity(path),schema=schema,edges=found,
                    producer=(doc.get('producer') if isinstance(doc,dict) else None),
                    code_producer=(doc.get('code',{}).get('producer') if isinstance(doc,dict) and isinstance(doc.get('code'),dict) else None))
                idx=len(index);index.append(rec)
                for edge in found:
                    edge_index[key(edge['exact_dataset_path'])].append(dict(metadata_index=idx,kind=edge['kind'],field=edge['field']))
        except Exception as exc:
            errors.append(dict(path=str(path),error=str(exc)))
    metadata=a.out/'CEAROI_PHYS_LOG_explicit-metadata-edges_v1.json.gz'
    with gzip.GzipFile(filename=str(metadata),mode='wb',mtime=0) as compressed, io.TextIOWrapper(compressed,encoding='utf-8') as meta_stream:
        json.dump(dict(records=index,schemas=dict(schemas),errors=errors,deferred=deferred),meta_stream,ensure_ascii=False)
    trailroot=roots['PROJECT']/'Boulder County Hiking Trails'
    trailindex=trailroot/'Trail index.csv';trailrecords={}
    if trailindex.is_file():
        trail_identity=file_identity(trailindex)
        with trailindex.open(encoding='utf-8-sig',newline='') as reader:
            for trail in csv.DictReader(reader):
                trailrecords[key(trailroot/trail['file'])]=dict(source_url=trail.get('source_url'),feature_ids=trail.get('feature_ids'),
                    collection=trail.get('collection'),index_path=str(trailindex),index_identity=trail_identity)
    counts=collections.Counter(); current=collections.Counter(); kinds=collections.Counter(); groups=collections.defaultdict(lambda:dict(count=0,remaining=0,representatives=[]))
    output=a.out/'CEAROI_PHYS_LOG_dataset-currentness_v2.jsonl'
    with output.open('w',encoding='utf-8') as stream:
        for row in prior:
            abs_path=roots[row['root']]/row['path']; refs=edge_index.get(key(abs_path),[])
            row['explicit_metadata_edges']=refs
            if row['lineage_status']=='UNRESOLVED_LINEAGE' and refs:
                if all(r['kind']=='per_feature_control_input_execution_reference' for r in refs):
                    row['lineage_status']='EXPLICIT_CONTROL_INPUT_EXECUTION_REFERENCE; WRITER_SNAPSHOT_AND_PAYLOAD_IDENTITY_OPEN'
                    row['data_role']='vector_derived_carving_control_input'
                else:
                    row['lineage_status']='EXACT_PATH_AND_SIZE_IN_METADATA_HASH_TABLE; PAYLOAD_NOT_REHASHED'
                if any(r['kind']=='explicit_archive_relocation_manifest' for r in refs):
                    row['lineage_status']='EXPLICIT_ARCHIVE_RELOCATION; SOURCE_GENERATION_AND_PAYLOAD_IDENTITY_OPEN'
                    row['currentness_state']='HISTORICAL_ARCHIVE_CURRENT_USE_UNRESOLVED'
            if abs_path.suffix.casefold()=='.gpx':
                try:
                    with abs_path.open('rb') as gpx_stream:
                        event,xml=next(ET.iterparse(gpx_stream,events=('start',)))
                    if xml.tag.endswith('gpx'):
                        row['gpx_root_metadata']=dict(creator=xml.attrib.get('creator'),version=xml.attrib.get('version'))
                        row['data_role']='contextual_route_reference_not_elevation'
                        row['currentness_state']='NOT_APPLICABLE_TO_WORLD_TERRAIN_CURRENTNESS'
                        row['v2_consistency']='NOT_APPLICABLE_CONTEXTUAL_ROUTE_DATA'
                        if row['lineage_status']=='UNRESOLVED_LINEAGE':
                            row['lineage_status']='GPX_CREATOR_METADATA_KNOWN; ORIGINAL_SOURCE_DERIVATION_OPEN'
                        if key(abs_path) in trailrecords:
                            row['route_source_record']=trailrecords[key(abs_path)]
                            row['lineage_status']='EXACT_TRAIL_INDEX_SOURCE_FEATURE_REFERENCE; CONTEXT_NOT_ELEVATION'
                except Exception as exc:
                    errors.append(dict(path=str(abs_path),operation='gpx_root_metadata',error=str(exc)))
            counts[row['lineage_status']]+=1;current[row['currentness_state']]+=1
            for ref in refs:kinds[ref['kind']]+=1
            group=groups[row['location_bucket_for_review']];group['count']+=1
            if row['lineage_status']=='UNRESOLVED_LINEAGE':
                group['remaining']+=1
                if len(group['representatives'])<3:group['representatives'].append(dict(root=row['root'],path=row['path']))
            stream.write(json.dumps(row,ensure_ascii=False)+'\n')
    debt=a.out/'CEAROI_PHYS_LOG_lineage-remaining-groups_v1.json'
    debt.write_text(json.dumps(dict(groups=dict(sorted(groups.items(),key=lambda p:-p[1]['remaining']))),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(dataset_records=sum(counts.values()),lineage_counts=dict(counts),currentness_counts=dict(current),
        scanned_metadata_candidates=candidate_count,matched_metadata_records=len(index),edge_kinds=dict(kinds),
        source_scan_cache=dict(path=str(cache),identity=cache_identity) if cache_identity else None,
        errors=errors,deferred=deferred,cells_decoded=0,payloads_hashed=0,
        outputs={p.name:dict(path=str(p),**file_identity(p)) for p in (output,metadata,debt)},
        warning='Explicit metadata edges prove recorded relationships, not current payload equality, source qualification, or v2 authority. GPX creator metadata is context, not complete original-source lineage.')
    (a.out/'CEAROI_PHYS_LOG_metadata-edges-summary_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'errors','deferred','outputs'}}),flush=True)


if __name__=='__main__':dispatch(main)
