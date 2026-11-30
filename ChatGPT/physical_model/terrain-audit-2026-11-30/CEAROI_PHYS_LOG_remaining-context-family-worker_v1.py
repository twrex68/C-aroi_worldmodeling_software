"""Metadata-only refinement: disambiguate generic basename collisions by recorded directory."""
import collections
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
B=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/remfamily_r2/out')
def sha(b):return hashlib.sha256(b).hexdigest()
def context(alias):
 root,rel=alias.split(':',1);parts=rel.split('/')
 if 'evidence' in parts:
  n=parts.index('evidence');return '/'.join(parts[:n+2])
 return root+':'+str(PurePosixPath(rel).parent)
def main(a):
 assert declared.record()['declaration']['no_world_region']
 rp=B/'CEAROI_PHYS_LOG_remaining-all-alias-code-metadata_v1.jsonl'
 fp=B/'CEAROI_PHYS_LOG_remaining-complete-name-family-candidates_v1.jsonl'
 rows=[json.loads(x) for x in rp.read_text(encoding='utf-8').splitlines()]
 fams=[json.loads(x) for x in fp.read_text(encoding='utf-8').splitlines()]
 original={}
 for f in fams:
  for r in f['members']:
   if r['sha256'] not in original:original[r['sha256']]=dict(sha256=r['sha256'],bytes=r['bytes'],remaining=r['remaining'],names={},all_aliases=r['all_aliases'])
   for n in r['name_candidates']:original[r['sha256']]['names'][n['alias']]=n
 groups=collections.defaultdict(dict)
 for h,r in original.items():
  for n in r['names'].values():groups[(context(n['normalized_alias']),n['family_basename'])][h]=r
 result=[]
 for (c,name),members in groups.items():
  pending=[r for r in members.values() if r['remaining']]
  if not pending:continue
  ns=[n for r in members.values() for n in r['names'].values() if context(n['normalized_alias'])==c and n['family_basename']==name]
  tokens=sorted({t.lower() for n in ns for t in n['version_tokens']})
  result.append(dict(directory_context=c,family_basename=name,remaining_identities=len(pending),remaining_bytes=sum(r['bytes'] for r in pending),complete_frozen_family_identities=len(members),complete_frozen_family_bytes=sum(r['bytes'] for r in members.values()),version_tokens=tokens,multiple_literal_version_tokens=len(tokens)>1,remaining_hashes=sorted(r['sha256'] for r in pending),all_member_hashes=sorted(members),literal_names=sorted({n['basename'] for n in ns}),all_aliases=sorted({n['alias'] for n in ns}),semantic_or_equivalence_status='NAME_AND_DIRECTORY_RELATIONSHIP_CANDIDATE_ONLY'))
 result.sort(key=lambda r:(-r['remaining_identities'],-r['remaining_bytes'],r['directory_context'],r['family_basename']))
 dep=[];project=[];unknown=[]
 for r in rows:
  aliases=[x for x in r['aliases'] if '.python-packages/' in x.replace('\\','/')]
  if aliases:
   package=aliases[0].replace('\\','/').split('.python-packages/',1)[1].split('/')[0];dep.append((r,package))
  elif r['selected_name']:project.append(r)
  else:unknown.append(r)
 available_names=sum(any(n['available_metadata_candidate'] for n in r['meaningful_name_candidates']) for r in rows)
 denies=[dict(sha256=r['sha256'],aliases=[v for v in r['alias_availability'] if v['status']=='ACCESS_DENIED']) for r in rows if any(v['status']=='ACCESS_DENIED' for v in r['alias_availability'])]
 pc=collections.defaultdict(list)
 for r,p in dep:pc[p].append(r)
 large=[r for r in result if r['remaining_identities']>=2]
 stats=dict(remaining_identities=len(rows),remaining_bytes=sum(r['bytes'] for r in rows),meaningful_name_available_by_stat=available_names,meaningful_name_only_unavailable_alias=sum(bool(r['selected_name']) and not any(n['available_metadata_candidate'] for n in r['meaningful_name_candidates']) for r in rows),hash_only_names=len(unknown),directory_name_candidate_groups=len(result),multi_identity_directory_name_candidate_groups=len(large),multiple_literal_version_token_groups=sum(r['multiple_literal_version_tokens'] for r in result),dependency_tree_origin_alias=dict(identities=len(dep),bytes=sum(r['bytes'] for r,p in dep),packages={p:dict(identities=len(rs),bytes=sum(r['bytes'] for r in rs)) for p,rs in sorted(pc.items())}),nondependency_named_alias=dict(identities=len(project),bytes=sum(r['bytes'] for r in project)),no_meaningful_name_alias=dict(identities=len(unknown),bytes=sum(r['bytes'] for r in unknown)),access_denied_alias_identities=len(denies),source_body_reads=0,target_executions=0,target_imports=0,world_cells_read=0,semantic_promotions=0,efficient_candidate_groups=large[:40],largest_context_groups=sorted(result,key=lambda r:-r['remaining_bytes'])[:30],inputs=[dict(path=str(p),sha256=sha(p.read_bytes())) for p in (rp,fp)])
 for name,rs in [('remaining-context-name-families',result),('remaining-access-denied-aliases',denies)]:
  (a.out/('CEAROI_PHYS_LOG_'+name+'_v1.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rs),encoding='utf-8')
 (a.out/'CEAROI_PHYS_LOG_remaining-context-family-summary_v1.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in stats.items() if k not in ('efficient_candidate_groups','largest_context_groups','inputs')}),flush=True)
if __name__=='__main__':dispatch(main)
