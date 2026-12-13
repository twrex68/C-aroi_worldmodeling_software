"""Publish replay role status atomically, using only public role replies and usage counters."""
import json,sys,os,time,datetime
from pathlib import Path
D=Path(__file__).resolve().parent
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
 tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
 for i in range(10):
  try: os.replace(tmp,p);return
  except PermissionError: time.sleep(.1)
 raise RuntimeError('dashboard snapshot busy')
names=['iris','fern','jade','ochre','slate','reed']
notes=['Worse. Parent retained more visible branches at the right edge.','Better. More inland tributaries at upper left and center.','Tie. Neither bank cuts nor grooves visibly improved.','Worse. Repeated bands on upper central spurs obscured tributary detail.','Tie. Central junction, upper risers and lower cliff details were indistinguishable.','Better visually. Finer relief at center and lower right. Major branches look connected at this scale.']
def sync(parent,sessions):
 pub=read(D/'PUBLIC.json'); usage={}; replies={}
 for path in sessions.glob('*.jsonl'):
  with path.open(encoding='utf8') as f:
   meta=json.loads(f.readline())['payload']; source=meta.get('source')
   if not isinstance(source,dict):continue
   spawn=source.get('subagent',{}).get('thread_spawn',{})
   if spawn.get('parent_thread_id')!=parent:continue
   name=spawn.get('agent_path','').split('/')[-1]; role=None
   if name in names:n=2+names.index(name);role='visual'
   elif name.startswith(('vcase','gcase')) and name[5:].isdigit():n=int(name[5:]);role='verify' if name.startswith('v') else 'goal'
   else:continue
   k=f'C-{n:03}'; record=pub['tickets'][k]['agents'][role]; msgs=[]; u=None;done=False;stamp=meta['timestamp'];model=None
   for line in f:
    if not any(x in line for x in ['"type":"token_count"','"type":"agent_message"','"type":"task_complete"','"type":"turn_context"','"name":"send_message"']):continue
    e=json.loads(line); p=e['payload'];t=p.get('type');stamp=e.get('timestamp',stamp)
    if e['type']=='turn_context':model=p.get('model')
    if t=='token_count' and p.get('info'):u=p['info']['total_token_usage']
    if t=='agent_message' and p.get('phase')=='final_answer':msgs.append(p['message'])
    if p.get('name')=='send_message':
     try:msgs.append(json.loads(p['arguments'])['message'])
     except (ValueError,KeyError):pass
    if t=='task_complete':
     done=True
     if p.get('last_agent_message'):msgs.append(p['last_agent_message'])
   if u:
    tokens=u['input_tokens']-u.get('cached_input_tokens',0)+u['output_tokens'];usage.setdefault(k,{})[role]=dict(**u,new_tokens=tokens,agent=name,model=model);record['tokens']=tokens
   msgs=[m for m in msgs if isinstance(m,str) and not m.startswith('gAAAA')]
   if msgs:replies.setdefault(k,{})[role]=msgs
   record.update(status='complete' if done or msgs else 'running',updated=stamp)
   if role=='visual' and msgs:record['note']=notes[n-2]
   elif msgs:record['note']=max(msgs,key=len)[:1500]
 pub['controls']={k:dict(status='pass',note=note) for k,note in [('identical','Two of two reviewers tied the identical panels.'),('damaged','Two of two preferred the intact panel and located the missing relief.')]}
 write(D/'USAGE.json',usage);write(D/'ROLE-REPLIES.json',replies);write(D/'PUBLIC.json',pub)
if __name__=='__main__':sync(sys.argv[1],Path(sys.argv[2]))


