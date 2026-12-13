"""Freeze only parent-authorized five exact project evidence contexts, metadata only."""
import collections
import csv
import hashlib
import json
import re
from pathlib import Path,PurePosixPath
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path(__file__).parent
BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
SOURCE=BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_source-groups_v1.csv'
FILES=BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_file-inventory_v1.csv'
CONTEXTS={'ChatGPT/world_model/evidence/'+v for v in ('hh35','fv31','fc35','fd29','la33')}
def sha(b):return hashlib.sha256(b).hexdigest()
def normalized(alias):
 root,rel=alias.split(':',1);rel=rel.replace('\\','/');return root,re.sub(r'^\.claude/worktrees/[^/]+/','',rel)
def name(alias):
 root,rel=normalized(alias);parts=rel.split('/');p=PurePosixPath(rel)
 if '/code_store/' in '/'+rel or re.fullmatch('[a-fA-F0-9]{32,128}',p.stem) or not re.search('[A-Za-z]',p.stem):return None
 if 'evidence' not in parts:return None
 n=parts.index('evidence');context='/'.join(parts[:n+2])
 if context not in CONTEXTS:return None
 return dict(alias=alias,normalized_alias=root+':'+rel,context=context,basename=p.name,family=re.sub(r'[_-][vr]\d+(?=[_.-]|$)','',p.name,flags=re.I))
def main(a):
 assert declared.record()['declaration']['no_world_region']
 csv.field_size_limit(33554432)
 shared=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv';before=sha(shared.read_bytes())
 with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
 assert len(team)>=5359
 excludes=collections.defaultdict(list)
 for r in team:excludes[r['sha256']].append('SHARED_SCOPED:'+r['semantic_review'])
 scratch=BASE/'au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json';s=json.loads(scratch.read_text(encoding='utf-8-sig'));assert len(s['pending'])==1094
 for r in s['pending']:excludes[r['sha256']].append('FROZEN1094_SCRATCH')
 shell=BASE/'au122/shellcapture_r1/out/CEAROI_PHYS_LOG_shell-source-reading-index_v1.json';s=json.loads(shell.read_text(encoding='utf-8-sig'));assert s['identities']==401
 for r in s['records']:excludes[r['sha256']].append('ASSIGNED401_SHELL')
 selected=[]
 with SOURCE.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   aliases=json.loads(r['all_locations']);matches=[v for alias in aliases if (v:=name(alias))]
   if matches:selected.append(dict(sha256=r['sha256'],aliases=aliases,matching_meaningful_aliases=matches,exclusion_reasons=excludes.get(r['sha256'],[])))
 hashes={r['sha256'] for r in selected};sizes=collections.defaultdict(set)
 with FILES.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   if r['sha256'] in hashes:sizes[r['sha256']].add(int(r['bytes']))
 assert all(len(sizes[h])==1 for h in hashes)
 families=collections.defaultdict(list)
 for r in selected:
  r['bytes']=next(iter(sizes[r['sha256']]));keys=sorted({v['context']+'/'+v['family'] for v in r['matching_meaningful_aliases']});r['all_family_candidates']=keys;r['assignment_family']=keys[0]
  families[keys[0]].append(r)
 pending=[r for r in selected if not r['exclusion_reasons']]
 chunks=[];current=[];count=total=0
 for family,members in sorted(families.items()):
  todo=[r for r in members if not r['exclusion_reasons']]
  if not todo:continue
  b=sum(r['bytes'] for r in todo)
  if current and(count+len(todo)>200 or total+b>2500000):chunks.append(current);current=[];count=total=0
  current.extend(todo);count+=len(todo);total+=b
 if current:chunks.append(current)
 # Parent only requires split above400/5MB, otherwise freeze all bounded pending.
 if len(pending)<=400 and sum(r['bytes'] for r in pending)<=5000000:chunks=[pending] if pending else []
 chunkrows=[]
 for n,records in enumerate(chunks):
  keys=sorted({r['assignment_family'] for r in records});chunkrows.append(dict(number=n,identities=len(records),source_bytes=sum(r['bytes'] for r in records),families=keys,records=sorted(records,key=lambda r:(r['assignment_family'],r['bytes'],r['sha256'])),complete_predecessor_family_context=[dict(family=k,members=families[k]) for k in keys]))
 result=dict(scope='PARENT_EXACT_FIVE_PROJECT_CONTEXTS_NO_TRANSITIVE_EXPANSION',contexts=sorted(CONTEXTS),alias_selection_rule='All original aliases whose meaningful filename has normalized evidence context exactly one of the five. Subdirectories inside that round retained; code_store/hash-only aliases do not select names, all aliases preserved.',original_all_context_identities=len(selected),original_all_context_bytes=sum(r['bytes'] for r in selected),pending_identities=len(pending),pending_bytes=sum(r['bytes'] for r in pending),excluded_predecessors=len(selected)-len(pending),shared_rows=len(team),shared_sha256=before,all_selected=selected,chunks=chunkrows,chunk_count=len(chunkrows),first_chunk_only_authorized=bool(len(pending)>400 or sum(r['bytes'] for r in pending)>5000000),context_counts={c:dict(all_identities=sum(any(n['context']==c for n in r['matching_meaningful_aliases']) for r in selected),pending_identities=sum(any(n['context']==c for n in r['matching_meaningful_aliases']) for r in pending)) for c in sorted(CONTEXTS)},inputs=[dict(path=str(p),sha256=sha(p.read_bytes())) for p in (SOURCE,FILES,shared,scratch,shell)],source_body_reads=0,target_imports=0,target_executions=0,world_cells_read=0,semantic_promotions=0)
 assert sha(shared.read_bytes())==before
 dest=a.out/'CEAROI_PHYS_LOG_five-context-source-scope_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(all_identities=len(selected),pending=len(pending),bytes=result['pending_bytes'],excluded=result['excluded_predecessors'],chunks=[dict(number=c['number'],identities=c['identities'],bytes=c['source_bytes'],families=len(c['families'])) for c in chunkrows],shared_rows=len(team),shared_sha256=before,scope_sha256=sha(dest.read_bytes()))),flush=True)
if __name__=='__main__':dispatch(main)
