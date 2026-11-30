"""Resolve exact legacy registry edges and group remaining metadata debts."""
import collections
import csv
import json
import re
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')


def bucket(root,path):
    # These are navigation buckets, never lineage or scientific classification.
    if path.startswith('.claude/worktrees/'):
        parts=path.split('/',3); path=parts[3]
    if '/.python-packages/' in '/'+path or '/site-packages/' in '/'+path:
        return 'dependency-fixtures-for-context-review'
    if path.startswith('v3_new_world/modeling/intermediates/'):
        return 'legacy-field-generation/'+('/'.join(path.split('/')[3:5]))
    if path.startswith('ChatGPT/world_model/evidence/'):
        return 'evidence/'+path.split('/')[3]
    if path.startswith('ChatGPT/'):
        return '/'.join(path.split('/')[:2])
    if root=='FSTORE':
        return 'FSTORE/'+('/'.join(path.split('/')[:3]))
    return '/'.join(path.split('/')[:2])


def main(a):
    assert declared.record()['declaration']['no_world_region']
    pointer=load_json(BASE/'INVENTORY_CURRENT.json'); assert pointer['complete']
    inventory=Path(pointer['directory'])
    summary=load_json(inventory/'CEAROI_PHYS_LOG_inventory-summary_v1.json')
    roots={r['name']:Path(r['path']) for r in summary['roots']}
    csvpath=inventory/'CEAROI_PHYS_LOG_file-inventory_v1.csv'
    allrows=[]; registries=[]; metadata_by_parent=collections.defaultdict(list)
    with csvpath.open(encoding='utf-8',newline='') as stream:
        for row in csv.DictReader(stream):
            allrows.append(row)
            if row['path'].endswith('/GENERATION_REGISTRY_20261001_v8.json'):
                registries.append(row)
            if row['kind']=='record' and row['path'].endswith('.json'):
                metadata_by_parent[(row['root'],str(Path(row['path']).parent).replace('\\','/'))].append(row['path'])
    gen_index=collections.defaultdict(list); registry_metadata=[]; errors=[]
    for row in registries:
        path=roots[row['root']]/row['path']
        try:
            doc=load_json(path)
            checkout=Path(row['path'].split('v3_new_world/',1)[0])
            for gen in doc['generations']:
                g=dict(registry=str(path),generation_id=gen['id'],generation_path=gen['path'],
                    recorded_status=gen['status'],producer=gen.get('producer'),authority=gen.get('authority'),
                    inputs=gen.get('inputs'),missing_inputs=gen.get('missing_inputs'),
                    tracked_runs=gen.get('tracked_runs'),upstream=gen.get('upstream'),
                    provenance_file=gen.get('provenance_file'),transitive_closure='UNASSESSED')
                gid=len(registry_metadata); registry_metadata.append(g)
                for file in gen.get('file_hashes',[]):
                    relative=(checkout/file['path']).as_posix()
                    gen_index[(row['root'],relative)].append(dict(registry_entry=gid,recorded_identity=file))
        except Exception as exc:
            errors.append(dict(path=str(path),error=str(exc)))
    counts=collections.Counter(); current=collections.Counter(); groups=collections.defaultdict(lambda:dict(
        count=0,initial_unresolved=0,resolved_by_registry=0,remaining=0,representatives=[]))
    output=a.out/'CEAROI_PHYS_LOG_dataset-currentness_v1.jsonl'
    with (BASE/'lineage_r1/out/CEAROI_PHYS_LOG_dataset-lineage_v1.jsonl').open(encoding='utf-8') as source, \
         output.open('w',encoding='utf-8') as dest:
        for line in source:
            old=json.loads(line); ident=(old['root'],old['path']); matched=gen_index.get(ident,[])
            matching=[r for r in matched if r['recorded_identity'].get('bytes')==old['bytes']]
            initial=old['lineage_status']=='UNRESOLVED_LINEAGE'
            state='UNRESOLVED'
            reason='No authority mapping establishes full current v2 consistency for this dataset.'
            if old.get('negative_record'):
                state='SUPERSEDED_OR_REJECTED_FOR_TERRAIN_USE'
                reason='Exact negative asset inventory record; retain for diagnosis, never infer approval.'
            if old['path'].endswith('drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy'):
                state='SUPERSEDED_NUMERICAL_RELIEF_GEOGRAPHY_ONLY_ALLOWED'
                reason='U3 geography-only ruling; array relief is historical, authored independent heights survive.'
            linkage=old['lineage_status']
            if initial and matching:
                linkage='EXACT_CHECKOUT_PATH_AND_SIZE_IN_GENERATION_REGISTRY; PAYLOAD_HASH_RECORDED_NOT_REHASHED'
            name=bucket(old['root'],old['path']); group=groups[name]; group['count']+=1
            group['initial_unresolved']+=int(initial); group['resolved_by_registry']+=int(initial and bool(matching))
            group['remaining']+=int(initial and not matching)
            if initial and len(group['representatives'])<4:
                parent=str(Path(old['path']).parent).replace('\\','/')
                group['representatives'].append(dict(root=old['root'],path=old['path'],bytes=old['bytes'],
                    registry_matches=matching,nearby_json_candidates=metadata_by_parent.get((old['root'],parent),[])))
            row=dict(root=old['root'],path=old['path'],bytes=old['bytes'],initial_lineage_status=old['lineage_status'],
                lineage_status=linkage,registry_matches=matching,currentness_state=state,currentness_reason=reason,
                v2_consistency='UNRESOLVED',location_bucket_for_review=name,
                scope_note='Navigation bucket is not a source or qualification assertion. No payload hash or cell read.')
            dest.write(json.dumps(row,ensure_ascii=False)+'\n'); counts[linkage]+=1; current[state]+=1
    index=a.out/'CEAROI_PHYS_LOG_legacy-registry-index_v1.json'
    index.write_text(json.dumps(dict(registries=[str(roots[r['root']]/r['path']) for r in registries],
        generation_records=registry_metadata,errors=errors),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    queue=a.out/'CEAROI_PHYS_LOG_lineage-continuation-groups_v1.json'
    queue.write_text(json.dumps(dict(groups=dict(sorted(groups.items(),key=lambda p:-p[1]['remaining'])),
        note='Representative metadata candidate paths are a review queue, not evidence of ownership.'),
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(dataset_records=sum(counts.values()),lineage_counts=dict(counts),currentness_counts=dict(current),
        registry_count=len(registries),generation_records=len(registry_metadata),errors=errors,
        outputs={p.name:dict(path=str(p),**file_identity(p)) for p in (output,index,queue)},cells_decoded=0,
        unresolved_closure='Historical registry path+size entries recover origin edges, not current payload byte identity or transitive scientific validity.')
    (a.out/'CEAROI_PHYS_LOG_lineage-continuation-summary_v1.json').write_text(
        json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'outputs','errors'}}),flush=True)


if __name__=='__main__':
    dispatch(main)
