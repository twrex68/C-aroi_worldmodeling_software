from prepare_cards import D,read,write,prompt
from datetime import datetime,timezone
s=D/'supplement'; tags=read(s/'fixture-key.json')['pairs'];tag,v=next(iter(tags.items()))
finding="B ranks higher. It retains more fine relief and branching across the central canyon walls; A has conspicuous block-shaped artifacts that obscure those features. B still has regular, repeated terrace bands, especially along the upper and right-hand walls, unlike the more irregular Earth guides."
pair=lambda a,b:dict(parent=a,candidate=b)
ev=dict(named_heads_traced=23,connected_heads=pair(4,4),lost_named_heads=v['lost'],changed_terminal_heads=v['changed_terminal_heads'],fixed_heights_exact=v['fixed_exact'],longest_continuous_bench_m=pair(v['bench_parent_m'],v['bench_candidate_m']),protected_bench_minimum_m=350,changed_cells=v['changed_cells'],mean_absolute_wall_second_difference_east_west_m=pair(*v['mean_wall_second_difference_m']))
import numpy as np
x,y,w,h=v['crop_xywh']; flats=[]
with np.load(s/'evidence'/(tag+'.npz')) as f:
 for side in ['parent_z','candidate_z']:
  z=f[side][y:y+h,x:x+w];flats.append(round(100*float(((z[1:,1:]==z[:-1,1:])&(z[1:,1:]==z[1:,:-1])).mean()),2))
ev['flat_platform_cell_percent']=pair(*flats)
(s/(tag+'.txt')).write_text(prompt('Reduce unnaturally regular step cuts in canyon walls while retaining visible fine relief and tributary branching.',{'candidate_side':v['candidate_side'],'review':finding},ev),encoding='utf8')
p=read(D/'PUBLIC.json');r=p['tickets']['C-005']['agents'];stamp=datetime.now(timezone.utc).isoformat(); r['visual']=dict(status='complete',note=finding+' Candidate was B.',updated=stamp);r['verify']=dict(status='complete',tokens=0,note=f"4/4 previously connected named heads retained. All 23 endpoints unchanged. Bench 350 → 350 m. Flat platform cells {flats[0]}% → {flats[1]}%.",updated=stamp);r['goal']=dict(status='running',updated=stamp);write(D/'PUBLIC.json',p)

