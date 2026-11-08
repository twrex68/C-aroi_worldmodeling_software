"""Trace saved-output terminal changes with the existing independent D8 checker.
REUSE CHECK: support19 raw transfer, inspector16 metric/binding, saved guard.
Read-only causal diagnosis; no new fit, terrain mutation or comparison image.
"""
import hashlib,json,os,time
from pathlib import Path
import numpy as np
import l3_source_support_v19 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'terminal_change_diagnosis_20261101';out.mkdir();started=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
cfg=read(ev/'all_rows_profile_20261101/profile.json');gen=Path(cfg['output']);report=read(gen/'report.json');assert sha(gen/'terrain_75m.npz')==report['payload_sha256']
with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid'];protected=d['source_protected']
with np.load(cfg['guard']) as d:free=d['allowed'];saved_terminal=d['terminals'];saved_receivers=d['receivers']
with np.load(gen/'terrain_75m.npz') as d:z=d['height_m']
with np.load(cfg['witness']) as d:edges=d['edges'];drops=d['drops']
q=read(cfg['qualification']);h,w=z.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric=geom.geom_grid(np.arange(h,dtype=float),np.arange(w,dtype=float))
before=S.raw_drainage_transfer(base,valid,metric);after=S.raw_drainage_transfer(z,valid,metric)
assert np.array_equal(before['terminals'],saved_terminal) and np.array_equal(before['receivers'],saved_receivers)
diff=valid&(before['terminals']!=after['terminals']);indices=np.flatnonzero(diff);r0=before['receivers'].ravel();r1=after['receivers'].ravel();f=free.ravel();bf=base.ravel();zf=z.ravel()
prescribed=np.full(z.size,-1,np.int64);prescribed[edges[:,0]]=edges[:,1]
def point(i):
 y,x=divmod(int(i),w);lat,lon=geom.latlon(float(y),float(x));return dict(index=int(i),yx=[y,x],lat=float(lat),lon=float(lon),editable=bool(f[i]),protected=bool(protected.ravel()[i]),before_m=float(bf[i]),after_m=float(zf[i]),old_terminal=int(before['terminals'].ravel()[i]),new_terminal=int(after['terminals'].ravel()[i]),old_receiver=int(r0[i]),new_receiver=int(r1[i]),prescribed_receiver=int(prescribed[i]))
records=[];crossings=set()
for start in indices:
 current=int(start);prefix=0
 while r0[current]==r1[current] and r0[current]>=0:current=int(r0[current]);prefix+=1;assert prefix<z.size
 divergent=current;route=[];steps=0
 while r1[current]>=0:
  next_=int(r1[current])
  if f[current] and not f[next_]:route.append([current,next_]);crossings.add((current,next_))
  current=next_;steps+=1;assert steps<z.size
 records.append(dict(start=point(start),first_divergence=point(divergent),unchanged_prefix_steps=prefix,new_free_to_held_crossings=route,new_route_steps_after_divergence=steps,terminal=point(current)))
details=[]
for p,t in sorted(crossings):
 y,x=divmod(p,w);neighbors=[]
 for dy in (-1,0,1):
  for dx in (-1,0,1):
   if not (dy or dx):continue
   yy,xx=y+dy,x+dx
   if 0<=yy<h and 0<=xx<w and valid[yy,xx]:neighbors.append(point(yy*w+xx))
 details.append(dict(source=point(p),target=point(t),neighbors=neighbors))
actual=zf[edges[:,0]]-zf[edges[:,1]]
receipt=dict(status='SAVED_TERMINAL_CHANGE_DIAGNOSIS_NOT_ACCEPTANCE',terrain_sha256=report['payload_sha256'],script_sha256=sha(__file__),changed_samples=int(diff.sum()),changed_editable=int(np.sum(diff&free)),changed_held=int(np.sum(diff&~free)),all_held_heights_exact=bool(np.array_equal(z[valid&~free],base[valid&~free])),all_protected_exact=bool(np.array_equal(z[protected],base[protected],equal_nan=True)),all_prescribed_descending=bool(np.all(actual>0)&np.all(actual>=drops-1e-7)),minimum_prescribed_drop_m=float(actual.min()),minimum_editable_height_m=float(z[free].min()),records=records,crossings=details,seconds=time.perf_counter()-started,terrain_attempts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as s:json.dump(receipt,s,indent=2);s.flush();os.fsync(s.fileno())
print(json.dumps(receipt),flush=True)
