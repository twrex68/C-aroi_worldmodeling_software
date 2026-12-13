"""Bounded metadata-only all-alias complement and name/version candidate families."""
import collections
import csv
import hashlib
import json
import re
import stat
from pathlib import Path, PurePosixPath
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
A=Path(__file__).parent
BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
CAT=BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_source-groups_v1.csv'
FILES=BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_file-inventory_v1.csv'
SHARED=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
SCRATCH=BASE/'au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json'
SHELL=BASE/'au122/shellcapture_r1/out/CEAROI_PHYS_LOG_shell-source-reading-index_v1.json'
ROOTS={'PROJECT':Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'),'FSTORE':Path('F:/LP-terrain')}
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(alias):
 root,rel=alias.split(':',1); rel=rel.replace('\\','/'); rel=re.sub(r'^\.claude/worktrees/[^/]+/','',rel)
 return root+':'+rel

def names(aliases,availability):
 out=[]
 for alias in aliases:
  clean=norm(alias); rel=clean.split(':',1)[1]; p=PurePosixPath(rel); stem=p.stem
  if '/code_store/' in '/'+rel or re.fullmatch(r'[a-fA-F0-9]{32,128}',stem) or not re.search(r'[A-Za-z]',stem):continue
  family=re.sub(r'[_-][vr]\d+(?=[_.-]|$)','',p.name,flags=re.I)
  # Naming candidate only: no AST, string-erasure or executable equivalence claim.
  out.append(dict(alias=alias,normalized_alias=clean,basename=p.name,family_basename=family,
                  version_tokens=re.findall(r'(?:^|[_-])([vr]\d+)(?=[_.-]|$)',p.name,flags=re.I),
                  available_metadata_candidate=availability.get(alias,{}).get('status')=='AVAILABLE_STAT_ONLY'))
 return out

def main(a):
 assert declared.record()['declaration']['no_world_region']
 csv.field_size_limit(33554432)
 initial_shared=sha(SHARED.read_bytes())
 with SHARED.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
 assert len(team)>=4874
 with CAT.open(encoding='utf-8-sig',newline='') as f:catalog=[dict(sha256=r['sha256'],aliases=json.loads(r['all_locations']),representative=r['representative']) for r in csv.DictReader(f)]
 assert len(catalog)==12496 and len({r['sha256'] for r in catalog})==12496
 allhash={r['sha256'] for r in catalog}; bytevalues=collections.defaultdict(set)
 with FILES.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   if r['sha256'] in allhash:bytevalues[r['sha256']].add(int(r['bytes']))
 assert all(len(bytevalues[h])==1 for h in allhash)
 exclusions=collections.defaultdict(set)
 for r in team:exclusions[r['sha256']].add('CURRENT_SHARED_SCOPED_STATE:'+r['semantic_review'])
 policy=load(A/'CEAROI_PHYS_LOG_source-review-states_v1.json')
 full=set(policy['full_body_aliases']); full|={'THIN_DISPATCH_BODY_REVIEW','EXACT_THIN_DISPATCH_BODY_REVIEW','EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW'}
 evidence=[]
 def walk(v,label):
  if isinstance(v,list):
   for x in v:walk(x,label)
  elif isinstance(v,dict):
   h=v.get('sha256')
   if h in allhash and any(v.get(k) in full for k in ('semantic_review','source_review','state','semantic_review_state','review_state','reading_state')):exclusions[h].add('EXPLICIT_COMPLETED_MAP:'+label)
   for x in v.values():
    if isinstance(x,(dict,list)):walk(x,label)
 for p in sorted(set(A.glob('CEAROI_PHYS_LOG_*coverage*.json'))|set(A.glob('CEAROI_PHYS_LOG_*reviewed-identities*.json'))):
  b=p.read_bytes();walk(json.loads(b),p.name);evidence.append(dict(path=str(p),sha256=sha(b)))
 scratch=load(SCRATCH);assert sha(SCRATCH.read_bytes())=='b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
 assert len(scratch['pending'])==1094
 for r in scratch['pending']:exclusions[r['sha256']].add('ALL_FROZEN1094_SCRATCH_ASSIGNED_OR_RESERVED')
 shell=load(SHELL);assert shell['identities']==401
 for r in shell['records']:exclusions[r['sha256']].add('ALL_ASSIGNED401_SHELL')
 remaining=[r for r in catalog if r['sha256'] not in exclusions]
 availability={}; failures=collections.Counter()
 for r in remaining:
  for alias in r['aliases']:
   root,rel=alias.split(':',1);p=ROOTS.get(root)
   if p is None:availability[alias]=dict(status='UNRESOLVED_ROOT',root=root);continue
   p=p/rel.replace('\\','/')
   try:
    s=p.stat();status='AVAILABLE_STAT_ONLY' if stat.S_ISREG(s.st_mode) else 'EXISTS_NOT_REGULAR_FILE'
    availability[alias]=dict(path=str(p),status=status,bytes=s.st_size,matches_frozen_size=s.st_size==next(iter(bytevalues[r['sha256']])))
   except PermissionError as e:availability[alias]=dict(path=str(p),status='ACCESS_DENIED',error=str(e))
   except FileNotFoundError as e:availability[alias]=dict(path=str(p),status='MISSING',error=str(e))
   except OSError as e:availability[alias]=dict(path=str(p),status='OTHER_OS_ERROR',error=str(e),errno=e.errno)
   failures[availability[alias]['status']]+=1
 # Name all original aliases too, to retain the complete frozen family context, including excluded siblings.
 byfamily=collections.defaultdict(set); rowmap={r['sha256']:r for r in catalog}
 for r in catalog:
  ns=names(r['aliases'],availability);r['meaningful_name_candidates']=ns
  r['bytes']=next(iter(bytevalues[r['sha256']]))
  for n in ns:byfamily[n['family_basename']].add(r['sha256'])
 rows=[]
 for r in remaining:
  checks=[dict(alias=x,**availability[x]) for x in r['aliases']]
  ns=r['meaningful_name_candidates'];available=[x for x in ns if x['available_metadata_candidate']]
  choice=sorted(available or ns,key=lambda n:(n['basename'].startswith('inspect_'),len(n['basename']),n['normalized_alias']))
  status='HAS_AVAILABLE_STAT_ALIAS' if any(x['status']=='AVAILABLE_STAT_ONLY' for x in checks) else ('ACCESS_DENIED_NO_AVAILABLE_ALIAS' if any(x['status']=='ACCESS_DENIED' for x in checks) else 'NO_AVAILABLE_STAT_ALIAS')
  rows.append(dict(**r,selected_name=choice[0] if choice else None,all_family_candidates=sorted({x['family_basename'] for x in ns}),availability_state=status,alias_availability=checks,semantic_review='NOT_REVIEWED_BY_THIS_METADATA_JOB',body_or_equivalence_claim=False))
 remhash={r['sha256'] for r in remaining};families=[]
 for family,hs in sorted(byfamily.items()):
  rem=sorted(hs&remhash)
  if not rem:continue
  members=[]
  for h in sorted(hs):
   r=rowmap[h];ns=[x for x in r['meaningful_name_candidates'] if x['family_basename']==family]
   members.append(dict(sha256=h,bytes=r['bytes'],remaining=h in remhash,exclusion_evidence=sorted(exclusions.get(h,[])),name_candidates=ns,all_aliases=r['aliases']))
  families.append(dict(family_basename=family,remaining_identities=len(rem),remaining_source_bytes=sum(rowmap[h]['bytes'] for h in rem),complete_frozen_family_identities=len(hs),complete_frozen_family_bytes=sum(rowmap[h]['bytes'] for h in hs),remaining_hashes=rem,members=members,relationship='BASENAME_WITH_EXPLICIT_VERSION_TOKEN_REMOVAL_CANDIDATE_ONLY_NOT_EQUIVALENCE',directories=sorted({str(PurePosixPath(n['normalized_alias']).parent) for x in members for n in x['name_candidates']})))
 families.sort(key=lambda f:(-f['remaining_identities'],-f['remaining_source_bytes'],f['family_basename']))
 # Unique assignment uses one selected name per hash. All alternative families above remain visible and may overlap.
 unique=collections.defaultdict(list)
 for r in rows:unique[r['selected_name']['family_basename'] if r['selected_name'] else 'UNNAMED_HASH_ONLY:'+r['sha256']].append(r)
 assigned=[dict(family_basename=k,identities=len(v),source_bytes=sum(r['bytes'] for r in v),hashes=sorted(r['sha256'] for r in v)) for k,v in unique.items()]
 assigned.sort(key=lambda f:(-f['identities'],-f['source_bytes'],f['family_basename']))
 summary=dict(scope='ORIGINAL12496_EXACT_CODE_CATALOG_ALL_ALIAS_METADATA_COMPLEMENT_ONLY',original_identities=len(catalog),original_source_bytes=sum(r['bytes'] for r in catalog),shared_cutoff_identities=len(team),shared_cutoff_sha256=initial_shared,excluded_original_hashes=len(allhash&set(exclusions)),remaining_identities=len(rows),remaining_source_bytes=sum(r['bytes'] for r in rows),unique_assignment_groups=len(unique),meaningful_basename_families=len(families),unnamed_hash_only_identities=sum(not r['selected_name'] for r in rows),availability_identity_states=dict(collections.Counter(r['availability_state'] for r in rows)),alias_stat_states=dict(failures),available_name_selection_not_hash_verified=True,complete_family_candidates_can_overlap=True,largest_by_bytes=sorted(assigned,key=lambda f:-f['source_bytes'])[:30],efficient_multiversion_candidates=[dict(family_basename=f['family_basename'],remaining_identities=f['remaining_identities'],remaining_source_bytes=f['remaining_source_bytes'],complete_frozen_family_identities=f['complete_frozen_family_identities']) for f in families if f['remaining_identities']>=3][:50],exclusion_inputs=evidence,scratch_scope=dict(path=str(SCRATCH),sha256=sha(SCRATCH.read_bytes()),excluded_pending=1094),shell_scope=dict(path=str(SHELL),sha256=sha(SHELL.read_bytes()),excluded=401),target_imports=0,target_executions=0,world_cells_read=0,semantic_promotions=0,new_source_body_reads=0,body_delta_or_equivalence_established=False)
 for name,value in [('remaining-all-alias-code-metadata',rows),('remaining-complete-name-family-candidates',families),('remaining-unique-name-groups',assigned)]:
  p=a.out/('CEAROI_PHYS_LOG_'+name+'_v1.jsonl');p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in value),encoding='utf-8')
 summary['inputs']=[dict(path=str(p),sha256=sha(p.read_bytes())) for p in (CAT,FILES,SHARED)]
 assert sha(SHARED.read_bytes())==initial_shared,'Shared map changed during metadata job; retain output and rerun after stable cutoff.'
 (a.out/'CEAROI_PHYS_LOG_remaining-family-metadata-summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in summary.items() if k not in ('exclusion_inputs','largest_by_bytes','efficient_multiversion_candidates','inputs')}),flush=True)
if __name__=='__main__':dispatch(main)
