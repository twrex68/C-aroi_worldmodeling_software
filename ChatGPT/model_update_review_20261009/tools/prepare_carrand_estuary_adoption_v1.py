"""Bind the accepted local bed connection and prepare native topology support."""
import hashlib,json,re
from pathlib import Path
R=Path(__file__).resolve().parents[3];W=R/'ChatGPT/world_model';P=W/'profiles';E=W/'evidence'
def read(p):return json.loads(p.read_bytes().decode('utf-8'))
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
def save(p,d):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(d,f,ensure_ascii=False,indent=2);f.write('\n')
def append(p,s):p.write_bytes(p.read_bytes()+s.encode('utf-8'))
c=read(P/'carrand_system_contract_v54.json');pending=c['pending_visual_decision'];assert pending['id']=='carrand_estuary_transition_v1'
control=read(R/pending['control']['path'])
approval=dict(schema='carrand-estuary-transition-author-approval-v1',author_reply='accepted proceed',approved=True,control=pending['control'],plate=pending['plate'],payload=control['payload'],verification=ref(E/'carrand_estuary_transition_verified_v1.json'),scope=control['scope'],terrain_adopted=False,hydrology_computed=False,implementation_standing='Accept this local joining-bed treatment and proceed with registered consumer integration. Exact fine Falls/island precedence and the upstream 250/400 m edge fragments remain separate implementation requirements.')
save(P/'carrand_estuary_transition_approval_v1.json',approval)
q=read(P/'carrand_estuary_review_v3.json')
save(P/'carrand_estuary_native_support_v1.json',dict(inputs=dict(approval=ref(P/'carrand_estuary_transition_approval_v1.json'),**{k:q['inputs'][k] for k in ('partition','patch','outlet','falls_terrain')})))
c['supersedes']=ref(P/'carrand_system_contract_v54.json');c['status']='Estuary channel and local joining bed approved. Integrate exact fine-priority terrain queries and original native coastline; preserve all prior arrays. Full terrain and hydrology remain unfinished.'
c['resolved_visual_decisions'].append(dict(pending,status='approved',author_reply=approval['author_reply'],approval=ref(P/'carrand_estuary_transition_approval_v1.json')))
c['pending_visual_decision']=None
c['estuary_bed_design']['local_transition_proposal'].update(approved=True,approval=ref(P/'carrand_estuary_transition_approval_v1.json'))
c['blockers'][8]='Estuary channel and local joining bed approved. Actual fine-priority/native-coast consumer integration remains; five upstream edge samples require their own 250/400 m reference. Final subcell joins, tailwater and hydraulics remain.'
c['next_work']=['Integrate the approved estuary and local joining bed into the actual system reader, preserving exact existing water/island values and original native coastline. Verify registered interpolation, coverage and component boundaries.','Inspect the five upstream edge samples against the full current reader and their own original water/bed supports; do not assign sea-level values.',*c['next_work'][2:]]
save(P/'carrand_system_contract_v55.json',c)
u='C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/'
para=f'**Current Saral integration:** The estuary channel and local joining-bed v4 are approved. [Contract v55](<{u}profiles/carrand_system_contract_v55.json>) records the reply “accepted proceed” and resumes the actual fine-priority/native-coast consumer integration. All prior assets remain governed by preservation catalogue v2; exact Falls/islands and five separate upstream edge samples must be respected. No visual decision is pending. Full terrain and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=W/name;s=p.read_bytes().decode('utf-8');s,k=re.subn(r'\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:para,s,count=1);assert k==1;p.write_bytes(s.encode('utf-8'))
append(R/'AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md',f'\n\n## Local estuary bed connection accepted, 11 October 2026\n\nThe author: **"accepted proceed"**. [Approval v1](<{u}profiles/carrand_estuary_transition_approval_v1.json>) binds the exact transition v4 control, payload and displayed plate. [Contract v55](<{u}profiles/carrand_system_contract_v55.json>) resolves the pending review and resumes physical integration. Earlier accepted channel/Falls/island geometry remains fixed; fine interfaces, remaining terrain stages and hydrology remain unfinished.\n')
append(W/'SARAL_INTEGRATION_AUDIT_2026-10-11.md','\n\n## SI-77: local joining-bed approval and integration resume\n\nThe author replies "accepted proceed" to the transition v4 plate. Approval v1 binds its exact image, float64 payload, control and independent verification. Contract v55 resolves the pending review. Continue actual registered bed queries with exact fine Falls/island precedence and native coastline; inspect the five remaining upstream edge samples using their own datums. No original array, superseded evidence or prior approval is replaced.\n')
print('Transition approval and contract v55 recorded; native support profile prepared.')
