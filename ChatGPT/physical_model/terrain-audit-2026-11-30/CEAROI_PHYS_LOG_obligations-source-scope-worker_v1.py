"""Original all-alias obligations code reconciliation, metadata only."""
import collections
import csv
import hashlib
import json
import re
from pathlib import Path,PurePosixPath
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

A=Path(__file__).parent
BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
SOURCE=BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_source-groups_v1.csv'
FILES=BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_file-inventory_v1.csv'
ACTIVE=BASE/'au122/refscope_r1/out/CEAROI_PHYS_LOG_reference-development-source-scope_v1.json'
RECENT=A/'CEAROI_PHYS_LOG_recent-round-source-coverage_v1.json'
PREFIX='ChatGPT/world_model/obligations/'
EXTS={'.py','.pyw','.pyi','.ps1','.sh','.bash','.cmd','.bat','.js','.mjs','.cjs','.ts','.tsx','.jsx','.c','.cc','.cpp','.h','.hpp','.rs','.go','.java','.cs','.r','.jl','.lua','.rb','.pl','.sql'}
EXCLUDE={'__pycache__','.venv','venv','.tox','node_modules','site-packages'}
def sha(b):return hashlib.sha256(b).hexdigest()
def match(alias):
 root,rel=alias.split(':',1);rel=re.sub(r'^\.claude/worktrees/[^/]+/','',rel.replace('\\','/'))
 if root not in ('PROJECT','FSTORE') or not rel.startswith(PREFIX):return None
 p=PurePosixPath(rel)
 if any(v in EXCLUDE for v in p.parts) or p.suffix.lower() not in EXTS:return dict(alias=alias,normalized=root+':'+rel,excluded=True,reason='ENVIRONMENT_CACHE_OR_NOT_SOURCE_EXTENSION')
 family=re.sub(r'[_-][vr]\d+(?=[_.-]|$)','',rel,flags=re.I)
 return dict(alias=alias,normalized=root+':'+rel,relative_source=rel,basename=p.name,family=family,excluded=False)

def main(a):
 assert declared.record()['declaration']['no_world_region']
 csv.field_size_limit(33554432)
 states=json.loads((A/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8-sig'))
 shared=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv';shared_sha=sha(shared.read_bytes())
 assert shared_sha=='52b8b38167462f8c1535456318b9415f7f03240e7125e9cf75770cb182800b52'
 with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
 assert len(team)==6221
 reviewed=collections.defaultdict(list);all_states=collections.defaultdict(list)
 for r in team:
  all_states[r['sha256']].append(dict(origin='SHARED6221',state=r['semantic_review'],path=r['path'],coverage_basis=r['coverage_basis']))
  if r['semantic_review'] in states['full_body_aliases']:reviewed[r['sha256']].append(all_states[r['sha256']][-1])
 rb=RECENT.read_bytes();assert sha(rb)=='198b2af762050c0a3f28c30de792c52d54beefdf181ed725491f2cca650aeaad'
 recent=json.loads(rb);assert len(recent['records'])==168
 for r in recent['records']:
  entry=dict(origin=str(RECENT),state=r['review_state'],path=r['path'])
  all_states[r['sha256']].append(entry)
  if r['review_state'] in states['full_body_aliases']:reviewed[r['sha256']].append(entry)
 ab=ACTIVE.read_bytes();assert sha(ab)=='b819d3256b601619d40c2af9712d31439177a8f2f9ad94aa70c0fbc2ec2a28d2'
 active=json.loads(ab)['chunks'][0]['records'];assert len(active)==138
 activehashes={r['sha256'] for r in active}
 selected=[];rejected=[]
 with SOURCE.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   aliases=json.loads(r['all_locations']);matches=[v for alias in aliases if (v:=match(alias))]
   good=[v for v in matches if not v['excluded']]
   if not good:
    if matches:rejected.append(dict(sha256=r['sha256'],aliases=aliases,matching_aliases=matches))
    continue
   h=r['sha256'];families=sorted({v['family'] for v in good})
   selected.append(dict(sha256=h,aliases=aliases,matching_source_aliases=good,family=families[0],all_family_candidates=families,
    known_states=all_states.get(h,[]),complete_evidence=reviewed.get(h,[]),active_assignment='REFERENCE_DEVELOPMENT138' if h in activehashes else None,
    scope_state='ALREADY_COMPLETE_EXACT_HASH' if reviewed.get(h) else 'ACTIVE_ASSIGNED_EXACT_HASH' if h in activehashes else 'PENDING_BODY_REVIEW'))
 sizes=collections.defaultdict(set);hs={r['sha256'] for r in selected}
 with FILES.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   if r['sha256'] in hs:sizes[r['sha256']].add(int(r['bytes']))
 for r in selected:
  assert len(sizes[r['sha256']])==1;r['bytes']=next(iter(sizes[r['sha256']]))
 families=collections.defaultdict(list)
 for r in selected:families[r['family']].append(r)
 pending=[r for r in selected if r['scope_state']=='PENDING_BODY_REVIEW']
 covered=[r for r in selected if r['scope_state']=='ALREADY_COMPLETE_EXACT_HASH']
 active_sel=[r for r in selected if r['scope_state']=='ACTIVE_ASSIGNED_EXACT_HASH']
 result=dict(scope='ORIGINAL_ALL_ALIAS_PROJECT_OBLIGATIONS_SOURCE_ONLY',selector=PREFIX,all_identities=len(selected),all_bytes=sum(r['bytes'] for r in selected),
  covered_identities=len(covered),covered_bytes=sum(r['bytes'] for r in covered),pending_identities=len(pending),pending_bytes=sum(r['bytes'] for r in pending),active_assigned_identities=len(active_sel),
  records=sorted(selected,key=lambda r:(r['family'],r['bytes'],r['sha256'])),pending=pending,excluded_location_candidates=rejected,
  full_family_context=[dict(family=k,members=v) for k,v in sorted(families.items())],
  shared_rows=len(team),shared_sha256=shared_sha,recent_approved_map=str(RECENT),recent_sha256=sha(rb),active_scope=str(ACTIVE),active_sha256=sha(ab),
  body_capture_within_parent_limit=len(pending)<=150 and sum(r['bytes'] for r in pending)<=2000000,
  original_source_catalog=str(SOURCE),original_source_catalog_sha256=sha(SOURCE.read_bytes()),source_body_reads=0,target_imports=0,target_executions=0,world_cells_read=0,shared_writes=0)
 assert sha(shared.read_bytes())==shared_sha
 p=a.out/'CEAROI_PHYS_LOG_obligations-source-scope_v1.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:result[k] for k in ('all_identities','all_bytes','covered_identities','covered_bytes','pending_identities','pending_bytes','active_assigned_identities','body_capture_within_parent_limit')}),flush=True)

if __name__=='__main__':dispatch(main)
