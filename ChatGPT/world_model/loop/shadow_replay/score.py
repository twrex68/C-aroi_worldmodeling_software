"""Apply previously locked reviews to a scratch controller ledger; never write the live registry."""
from pathlib import Path
from types import SimpleNamespace as Args
import sys
from publish_roles import D,read,write
sys.path.insert(0,str(D.parent))
import loop
def main():
 root=D.parents[3]; reg=D.parent/'CANDIDATES.json'; original=loop.sha256(reg)
 pubs=read(D/'PUBLIC.json'); us=read(D/'USAGE.json')
 history={c['id']:c for c in read(reg)['candidates']}
 runs=['c00209/candidate_r1','c00309/finish_r4','c00409/candidate_r2','c00509/candidate_r1','c00609/finish_r2','c00710/candidate_r1']
 ledger=dict(schema='shadow-only',candidates=[],releases=[dict(from_index=0,candidates=6,seconds=1)],controls=[])
 for n,run in enumerate(runs,2):
  k=f'C-{n:03}'; t=pubs['tickets'][k]; roles=t['agents']; d=D/k
  assert all(x['status']=='complete' and isinstance(x['tokens'],int) for x in roles.values())
  v=read(d/'VERIFY.json');v.update(tokens=roles['verify']['tokens'],agent_summary=roles['verify']['note']);write(d/'VERIFY-SUMMARIZED.json',v)
  vis=['worse','better','same','worse','same','better'][n-2];g=['revise','revise','revise','unsure','revise','revise'][n-2]
  assert g in roles['goal']['note'].lower()[:16]
  c=dict(id=k,thread=k,round=1,state='open',lane='canyon',parent=history[k]['parent']);ledger['candidates'].append(c)
  if n in (2,6):loop.cmd_control(ledger,Args(result='pass',id=k,note='Identical tie and damaged relief ranked lower.'))
  out=D.parent.parent/'evidence'/run/'out'
  rel=lambda p:p.relative_to(root).as_posix()
  loop.cmd_close(ledger,Args(id=k,root=str(root),seconds=0,tokens=None,failed=False,plate=rel(out/'CANDIDATE-FULL-50m.png'),surface=rel(out/'LATEST-COMPLETE-50m.npz'),claims=rel(d/'CLAIMS.json'),verify=rel(d/'VERIFY-SUMMARIZED.json')))
  if c['state']=='plate':
   loop.cmd_visual(ledger,Args(id=k,verdict=vis,note=roles['visual']['note'],tokens=roles['visual']['tokens']))
   loop.cmd_goal(ledger,Args(id=k,disposition=g,note=roles['goal']['note'],suggest=roles['goal']['note'] if g=='revise' else '',best='',tokens=roles['goal']['tokens']))
   outcome=g
  else:outcome='verification veto · diagnostic goal only: '+g
  t['disposition']=outcome+' · author: '+history[k]['author']['verdict']
  if n==4:roles['goal']['note']+=' Controller clarification: the fixed checks establish integrity. They do not establish the banks improved.'
  if n==5:roles['verify']['note']+=' The 39,431 count measures initial channel samples. Head IDs in this case are retrospective diagnostics.'
  if n==7:roles['verify']['note']+=' The width figures describe bench widths. The fixed transect longest bench fell from 350 m to 100 m.'
 assert [c['state'] for c in ledger['candidates']]==['plate']*4+['failed']*2
 assert sum(len(v) for v in us.values())==18
 assert loop.sha256(reg)==original
 write(D/'SCRATCH-LEDGER.json',ledger)
 pubs['summary']=dict(status='Complete · live release held',note='Six matched-age cases, 18 independent reviews. Visual direction agreed on 4/6. Goal calls agreed on 3/6, including one diagnostic-only call. Both controls passed twice. C-006 and C-007 failed named-route retention. No terrain ran or baseline moved.')
 write(D/'PUBLIC.json',pubs)
 print('Totals',[(k,sum(a['new_tokens'] for a in v.values())) for k,v in us.items()])
if __name__=='__main__':main()
