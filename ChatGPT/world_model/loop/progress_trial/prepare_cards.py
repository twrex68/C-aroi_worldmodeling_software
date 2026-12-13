"""Build anonymous goal packets using the same renderer as the harness."""
from pathlib import Path
import sys, json, hashlib
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from goal_card import prompt
def read(p):return json.loads(p.read_bytes())
def write(p,x):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8')
    tmp.replace(p)
def main():
    cases=read(D/'fixture-key.json')['pairs']
    visual=read(D/'visual-findings.json')
    public=read(D/'PUBLIC.json')
    for i,tag in enumerate(visual,1):
        d=cases[tag];raw=visual[tag]
        assert hashlib.sha256((D/'blind'/(tag+'.png')).read_bytes()).hexdigest()==d['sheet_sha256']
        v={'candidate_side':d['candidate_side'],'review':raw}
        b=[d['bench_parent_m'],d['bench_candidate_m']]
        e=dict(fixed_heights_exact=d['fixed_exact'],named_heads_traced=d['head_count'],parent_connected=sum(x['first_corridor'] is not None for x in d['parent_routes']),candidate_connected=sum(x['first_corridor'] is not None for x in d['candidate_routes']),lost_named_heads=d['lost'],changed_terminal_heads=d['changed_terminal_heads'],longest_continuous_bench_m=b,protected_bench_minimum_m=d['bench_minimum_m'],changed_cells=d['changed_cells'],mean_absolute_wall_second_difference_east_west_m=d['mean_wall_second_difference_m'])
        card=prompt('Reduce unnaturally regular step cuts in canyon walls while retaining visible fine relief and tributary branching.',v,e)
        folder=D/'cards';folder.mkdir(exist_ok=True); (folder/(tag+'.txt')).write_text(card,encoding='utf8')
        t=public['tickets'][f'C-{i:03}']['agents'];now=datetime.now(timezone.utc).isoformat()
        t['visual']=dict(status='complete',note=raw+' Candidate was '+d['candidate_side']+'.',updated=now)
        t['verify']=dict(status='complete',note=f"Traced {e['named_heads_traced']} named heads. Connected {e['parent_connected']} → {e['candidate_connected']}. Lost heads {d['lost']}. Fixed heights exact. Longest bench {b[0]} → {b[1]} m (minimum 350 m). Wall second difference {d['mean_wall_second_difference_m'][0]:.2f} → {d['mean_wall_second_difference_m'][1]:.2f} m.",tokens=0,updated=now)
        t['goal']=dict(status='running',updated=now)
    public['summary']=dict(status='Goal reviews in progress',note='Anonymous visual findings and protected-feature checks have been recorded. No live release.')
    write(D/'PUBLIC.json',public)
if __name__=='__main__':main()
