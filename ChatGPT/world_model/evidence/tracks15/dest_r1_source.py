from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')
from world_model.evidence.e024rake47.check import route
from world_model.evidence.e024rake47.trace_network import count
from scipy import ndimage as nd
import hashlib
files=[('relief50/build_r3','c37892e38b33683e8386c0c8be942546923e3a43939a46002c7b3f2e00c6d31a'),('sides51/build_r2','c7979d0b232aa4bbee028a9c6e7b45307637241af888126647296f05e8cb16b2'),('profiles53/build_r2','f4779a79c2ad0e31ff8dcb10c84314e7d763bc4b021c79345572f469d5c5147e')]

p=D.parent/files[2][0]/'out/SURFACE.npz'
assert hashlib.sha256(p.read_bytes()).hexdigest()==files[2][1]
with np.load(p) as f:
    h=f['ground'];q=f['proposal'];wet=f['wet'];edge=f['edge'];donors=f['donors'];receivers=f['receivers']
assert np.isfinite(q).all()
dry=~(wet|edge)
ids=np.arange(h.size,dtype=np.int32)
y,x=np.indices(h.shape)
def trace(z):
    rec=route(z).ravel()
    rec[~dry.ravel()]=ids[~dry.ravel()]
    end=rec.copy()
    for _ in range(24):
        nxt=end[end]
        if np.array_equal(end,nxt):break
        end=nxt
    assert np.array_equal(end,rec[end])
    return rec,end
rec,end=trace(h)
test,dest=trace(q)
assert not np.any(dry.ravel()[end])
assert np.array_equal(rec[donors],receivers)
base=read(D/'basin_r1/out/basins.json')
assert np.count_nonzero(dry.ravel()&wet.ravel()[end])==base['wet_bound']
with np.load(D/'basin_r1/out/masks.npz') as f:
    primary=f['primary'];reserved=f['comparison']
from scipy.ndimage import distance_transform_edt
omit=distance_transform_edt(~reserved)<=40
assert not (primary&omit).any()
view=(y>=240)&(x>=240)&(y<=1040)&(x<=1040)
se=(y>640)&(x>640)
stats={}
for name,region in [('panel',dry),('view',view),('southeast',se&view),('primary',primary),('outer_southeast',se&view&~primary)]:
    a=np.flatnonzero(region&dry)
    w=wet.ravel()[end[a]]
    side=end[a[~w]]
    row,col=np.divmod(side,h.shape[1])
    b=dict(dry=len(a),river=int(w.sum()),edge=len(side),river_pct=round(100*w.mean(),2),edge_exits=int(len(np.unique(side))),interior_edge=int(np.count_nonzero((row>0)&(row<1280)&(col>0)&(col<1280))))
    assert b['dry']==b['river']+b['edge']
    stats[name]=b
a=np.flatnonzero(primary)
outlet=np.ravel_multi_index(tuple(base['selected']['primary']['outlet']),h.shape)
terminal=rec[outlet]
assert (end[a]==terminal).all() and wet.flat[terminal]
d=dest[a]
held=np.intersect1d(donors,a)
def count_true(t):return int(np.count_nonzero(t))
# Find the first departure without conflating the same ultimate river with the same divide.
boundary=test.copy()
boundary[~primary.ravel()]=ids[~primary.ravel()]
for _ in range(24):
    if np.array_equal(boundary,boundary[boundary]):break
    boundary=boundary[boundary]
exits=boundary[a]
rim=a[~primary.ravel()[test[a]]]
pit=dry.ravel()[d]
parts=dict(original_wet_cell=count_true(d==terminal),different_wet_cell=count_true(wet.ravel()[d]&(d!=terminal)),dry_stop=count_true(pit),edge=count_true(~wet.ravel()[d]&~pit))
assert sum(parts.values())==len(a)
probe=dict(cells=len(a),changed_links=count_true(rec[a]!=test[a]),fixed_donors=len(held),donor_links_changed=count_true(rec[held]!=test[held]),donor_heights_changed=count_true(h.ravel()[held]!=q.ravel()[held]),terminal_counts=parts,distinct_dry_stops=len(np.unique(d[pit])),direct_departures=len(rim),original_exit_retained=bool(test[outlet]==terminal),first_leave_to_same_water=count_true(exits==terminal),first_leave_to_dry=count_true(dry.ravel()[exits]&~primary.ravel()[exits]),internal_stops=count_true(primary.ravel()[exits]),outside_donors_entering=count_true(~primary.ravel()&primary.ravel()[test]))
save('destinations.json',dict(baseline=stats,primary_archived_proposal=probe))

