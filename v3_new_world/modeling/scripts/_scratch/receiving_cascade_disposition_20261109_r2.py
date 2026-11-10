"""Connected-window cascade disposition on the fixed r5 surface, revision 2.
r2 corrects two r1 defects: (1) spill destinations now come from a boundary-
seeded priority-flood linkage on the fitted surface, validated cell-by-cell
against the saved spill-depth field, instead of raw-receiver terminals of
sill rim cells, which dropped the overflow of 156 locally-inward-draining
sills; (2) the system balance treats the kernel's unmet loss as unsatisfied
evaporative demand (a phantom input), not an output, which r1 double-signed.
REUSE CHECK: the saved r5 arrays, depression labels and stage curves from
receiving_fit_surface_checks_20261109; the accepted L8 native forcing exactly
as the 9 Nov water runs; the qualified transient kernel and the verified
pool-merge hierarchy method from receiving_fit_pool_hierarchy_20261109; the
same two-pool cascade and split-flow fixtures. Disposition evidence only: no
terrain change, no pond/lake/drainage acceptance, no attempt, no layout.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,heapq
import numpy as np
from scipy import ndimage
class Budget(Exception):pass
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_cascade_disposition_20261109_r2';work=ev/'_w_rcd3_20261109';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
NB8=np.ones((3,3),bool)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import cearoi_s12_sheet_geom_v3 as G
 import cearoi_climate_loader_v1 as CL
 import cearoi_hydro_v2 as H
 import cearoi_route_v4 as R
 import c1_greenhouse_tunes_v1 as EBM
 S0=EBM.S0_CEAROI*1.002;LAPSE=6.5e-3;BAND_M=50.0;N_YEARS=15
 assert sha(R.__file__)=='d05a9d7f9693858ad1457385dc8ae3635e980891d9606536454a03d312df98dd'
 year_s=np.full(16,H.PHASE_D*86400.0);z16=np.zeros(16)
 calls=[0]
 def pool_once(lev,vol,inflow,sill,width,s0):
  calls[0]+=1
  if calls[0]>150000:raise Budget('window kernel-call budget')
  h,_=R.qualify_transient_level_pool(lev,vol,inflow,year_s,sill_m=sill,outlet_width_m=width,coefficient_m05_per_s=1.7,initial_storage_m3=min(max(float(s0),0.),float(vol[-1])),substeps=24,connected_pool_verified=True)
  return h
 def solve_pool(lev,vol,inflow,sill,width):
  state=0.;last=None;hist=None;years=0
  for yr in range(N_YEARS):
   hist=pool_once(lev,vol,inflow,sill,width,state);start=state;state=float(hist['storage_m3'][-1]);years=yr+1
   if last is not None and abs(state-last)<=max(1e-3,1e-4*state):break
   last=state
  S=hist['storage_m3']
  resid=float(S[0]+inflow.sum()-hist['unmet_loss_m3'].sum()-hist['outflow_m3'].sum()-S[-1])
  return dict(outflow=hist['outflow_m3'].copy(),minS=float(S.min()),maxS=float(S.max()),unmet=float(hist['unmet_loss_m3'].sum()),dS=float(S[-1]-S[0]),years=years,residual=resid)
 # Fixtures FIRST: the same solve path plus one-pass propagation.
 def fixture():
  lev=np.array([0.,1.,2.,3.]);vol=np.array([0.,100.,200.,300.])
  inflowA=np.full(16,50.0)
  a=solve_pool(lev,vol,inflowA,2.0,1.0)
  # Cascade: B receives exactly A's overflow once.
  b=solve_pool(lev,vol,a['outflow'],2.0,1.0)
  sysres=float(inflowA.sum()-a['dS']-a['unmet']-b['dS']-b['unmet']-b['outflow'].sum())
  assert abs(sysres)<1e-6,('cascade balance',sysres)
  assert abs(a['outflow'].sum()-(inflowA.sum()-a['dS']-a['unmet']))<1e-6
  # Split flow: A's overflow divided 0.5/0.5 to B and C, nothing duplicated.
  b2=solve_pool(lev,vol,a['outflow']*0.5,2.0,1.0);c2=solve_pool(lev,vol,a['outflow']*0.5,2.0,1.0)
  sys2=float(inflowA.sum()-a['dS']-a['unmet']-b2['dS']-b2['unmet']-b2['outflow'].sum()-c2['dS']-c2['unmet']-c2['outflow'].sum())
  assert abs(sys2)<1e-6,('split balance',sys2)
  return dict(cascade_residual_m3=sysres,split_residual_m3=sys2,a_outflow_m3=float(a['outflow'].sum()))
 fx=fixture();print(json.dumps(dict(fixtures=fx)),flush=True)
 # Load the fixed r5 surface and the saved check artifacts.
 fit=ev/'receiving_join_fit_20261108_r5';fr=read(fit/'READBACK.json');fi=read(fit/'INPUTS.json')
 checks=ev/'receiving_fit_surface_checks_20261109';srep=read(checks/'READBACK.json');dg=read(checks/'DEPRESSION_GEOMETRY.json')
 assert sha(fit/'fitted.npz')==fr['payload_sha256']==srep['fit_sha256'] and sha(checks/'depressions.npz')==srep['depressions_sha256']
 with np.load(fit/'fitted.npz') as f:z=f['height_m'];valid=f['valid']
 with np.load(fit/'raw_routing.npz') as f:terminals=f['terminals'];edge=f['edge']
 with np.load(checks/'depressions.npz') as f:labels=f['labels'];depth=f['spill_depth_m']
 frame=read(ev/'production_single_support_20261103/READBACK.json')['frame'];y0,y1,x0,x1=fi['window_yxyx'];W=z.shape[1]
 geom=G.sheet_geom('lp',frame=frame);yy,xx=np.meshgrid(np.arange(y0,y1,dtype=float),np.arange(x0,x1,dtype=float),indexing='ij')
 plat,plon,area_km2=geom.forward_cells(yy.ravel(),xx.ravel());area=(area_km2*1e6).reshape(z.shape)
 plat=plat.reshape(z.shape);plon=plon.reshape(z.shape)
 # Forcing, the accepted native convention (identical to the 9 Nov runs).
 A2,a2m=CL.load('air2d',purpose='solve',expect_keys=['T_surface_phases','elev','land','lat'])
 PR,prm=CL.load('precip',purpose='solve',expect_keys=['P_rate_phases','P_rate_annual','lat'])
 Tc=A2['T_surface_phases'].astype(np.float32);Ec=A2['elev'].astype(np.float64);latc=A2['lat'].astype(np.float64)
 Pr=PR['P_rate_phases'].astype(np.float32);Pa=PR['P_rate_annual'].astype(np.float64)
 Rc,Cc=Ec.shape;Ra_lat=H.toa_phase_mean(latc,S0)
 sel=valid;pla=plat[sel];plo=plon[sel];zp=z[sel];wat=(depth>1e-7)[sel];npx=int(sel.sum())
 fr_=np.interp(pla,latc,np.arange(Rc)) if latc[0]<latc[-1] else np.interp(-pla,-latc,np.arange(Rc))
 fcol=(plo%360.0)/(360.0/Cc)
 i0=np.clip(np.floor(fr_).astype(np.int64),0,Rc-2);wr=np.clip(fr_-i0,0,1)
 j0=np.floor(fcol).astype(np.int64)%Cc;wc=fcol-np.floor(fcol);j1=(j0+1)%Cc
 band=np.floor(zp/BAND_M).astype(np.int64);bmin=int(band.min());NBn=int(band.max())-bmin+1
 corners=[(i0,j0,(1-wr)*(1-wc)),(i0,j1,(1-wr)*wc),(i0+1,j0,wr*(1-wc)),(i0+1,j1,wr*wc)]
 keys=np.concatenate([((ci*Cc+cj)*NBn+(band-bmin))*2+wat.astype(np.int64) for ci,cj,_ in corners])
 uk,inv=np.unique(keys,return_inverse=True);inv=inv.reshape(4,npx)
 uw=(uk%2).astype(bool);b=(uk//2)%NBn+bmin;cell=(uk//2)//NBn;ccell=(uk//2)//NBn;ci=ccell//Cc;cj=ccell%Cc;zb=(b+0.5)*BAND_M
 Pmm=(Pr[:,ci,cj].T*H.PHASE_D/360.0).astype(np.float32).copy()
 Tb=(Tc[:,ci,cj].T-LAPSE*(zb-np.maximum(Ec[ci,cj],0.0))[:,None]).astype(np.float32).copy()
 Ra=Ra_lat[:,ci].T.astype(np.float32).copy()
 run,aet,pet,swe,gl=H.bucket(Pmm,Tb,Ra,Pa[ci,cj],zb,uw,N_YEARS)
 runoff=np.zeros((npx,16),np.float64)
 for k,(_,_,w) in enumerate(corners):runoff+=w[:,None]*run[inv[k]]
 runoff_m3=runoff*(area[sel][:,None]*1e-3)
 term=terminals[sel];tcomp=labels.ravel()[term];tedge=edge.ravel()[term]
 ncomp=int(labels.max());recs={r['label']:r for r in dg['components']}
 edge_direct=np.zeros(16)
 for p in range(16):edge_direct[p]=float(runoff_m3[tedge,p].sum())
 stray=int(((tcomp==0)&~tedge).sum());assert stray==0
 # Per-terminal catchment inflow for every component.
 usem=tcomp>0
 ut,tinv=np.unique(term[usem],return_inverse=True);tin=np.zeros((ut.size,16))
 for p in range(16):tin[:,p]=np.bincount(tinv,weights=runoff_m3[usem,p],minlength=ut.size)
 t2row={int(t):k for k,t in enumerate(ut)};utcomp=labels.ravel()[ut]
 cellw=float(np.sqrt(np.median(area[sel])))
 # Spill-destination graph by boundary-seeded priority flood on the fitted
 # surface. The flood's parent chains are the escape routes; the computed
 # water level must reproduce the saved spill-depth field cell for cell.
 objs=ndimage.find_objects(labels)
 HN,WN=z.shape
 border=np.zeros(z.shape,bool);border[0,:]=border[-1,:]=True;border[:,0]=border[:,-1]=True
 adjinv=ndimage.binary_dilation(~valid,structure=NB8)&valid
 lvl=None;seed_mode=None
 for mode in ('border_and_unowned','border_only'):
  seeds=valid&(border|adjinv) if mode=='border_and_unowned' else valid&border
  lv=np.full(z.size,np.inf);par=np.full(z.size,-1,np.int64);kind=np.zeros(z.size,np.int8);done=np.zeros(z.size,bool);ordr=np.full(z.size,-1,np.int64)
  heap=[];zr=z.ravel();vr=valid.ravel();br=border.ravel()
  for f in np.flatnonzero(seeds.ravel()):heap.append((float(zr[f]),int(f),-1))
  heapq.heapify(heap);cnt=0
  while heap:
   l,f,p=heapq.heappop(heap)
   if done[f]:continue
   done[f]=True;lv[f]=l;par[f]=p;ordr[f]=cnt;kind[f]=1 if (p<0 and br[f]) else (2 if p<0 else 0);cnt+=1
   fy,fx=divmod(f,WN)
   for dy in(-1,0,1):
    for dx in(-1,0,1):
     if dy==0 and dx==0:continue
     ny,nx=fy+dy,fx+dx
     if 0<=ny<HN and 0<=nx<WN:
      g=ny*WN+nx
      if vr[g] and not done[g]:heapq.heappush(heap,(max(float(zr[g]),l),g,f))
  dz=(lv.reshape(z.shape)-z)[labels>0]-depth[labels>0]
  if np.abs(dz).max()<1e-6:
   lvl=lv;parent=par;seedkind=kind;floodorder=ordr;seed_mode=mode;break
 assert lvl is not None,'priority-flood level does not reproduce the saved spill depths under either seeding'
 print(json.dumps(dict(seed_mode=seed_mode,depth_match_max_abs=float(np.abs((lvl.reshape(z.shape)-z)[labels>0]-depth[labels>0]).max()))),flush=True)
 dests={}
 lr=labels.ravel()
 for lab in range(1,ncomp+1):
  cf=np.flatnonzero(lr==lab)
  entry=int(cf[np.argmin(floodorder[cf])])
  p=int(parent[entry]);dest=None;last=entry
  while p>=0:
   l2=int(lr[p])
   if l2>0 and l2!=lab:dest=((l2,int(terminals.ravel()[p])),1.0);break
   last=p;p=int(parent[p])
  if dest is None:
   dest=(('EDGE',-1),1.0) if seedkind[last]==1 else (('UNOWNED',-1),1.0)
  dests[lab]=[dest]
 no_exit=[l for l in dests if not dests[l]]
 # Topological order over the component graph (Kahn); cycles reported.
 adj={l:[k[0] for k,_ in dests[l] if k[0] not in ('EDGE','UNOWNED')] for l in dests}
 indeg={l:0 for l in dests}
 for l in adj:
  for d in adj[l]:indeg[d]+=1
 queue=[l for l in dests if indeg[l]==0];order=[]
 while queue:
  l=queue.pop();order.append(l)
  for d in adj[l]:
   indeg[d]-=1
   if indeg[d]==0:queue.append(d)
 cyclic=sorted(set(dests)-set(order))
 print(json.dumps(dict(components=ncomp,no_exit=no_exit,cyclic=cyclic,edge_direct_annual=float(edge_direct.sum()))),flush=True)
 # Solve in topological order, delivering overflow exactly once.
 incoming={l:{} for l in dests}   # lab -> {terminal flat or -1: phases}
 results={};to_edge=np.zeros(16);to_unowned=np.zeros(16);to_unresolved=0.;OPEN57=57
 def curve(rec):
  sc=rec['storage_curve'];lev0=np.asarray(sc['level_m']);vol0=np.asarray(sc['volume_m3'])
  lev=[float(lev0[0])];vol=[0.0]
  for lv,vv in zip(lev0[1:],vol0[1:]):
   if vv>vol[-1]+1e-9 and lv>lev[-1]+1e-9:lev.append(float(lv));vol.append(float(vv))
  if len(lev)<2:return None
  spill=float(lev[-1]);ext=np.arange(1,9)*0.25
  return np.r_[lev,spill+ext],np.r_[vol,vol[-1]+ext*rec['area_m2']],spill
 def solve_multi(lab,rec,leaf_extra):
  # Verified-hierarchy fill-spill-merge, the receiving_fit_pool_hierarchy
  # method, with upstream deliveries entering at their landing leaves.
  sl=objs[lab-1];ylo,xlo=sl[0].start,sl[1].start
  m=labels[sl]==lab;zc=z[sl].astype(float);ac=area[sl]
  cy,cx=np.nonzero(m);ncell=cy.size;zv_all=zc[cy,cx];av_all=ac[cy,cx]
  orderv=np.argsort(zv_all,kind='stable')
  idx=np.full((m.shape[0]+2,m.shape[1]+2),-1,np.int64);ins=np.zeros(ncell,bool);par=np.arange(ncell)
  def find(a):
   while par[a]!=a:par[a]=par[par[a]];a=par[a]
   return int(a)
  nodes=[];r2n={}
  for s in orderv:
   s=int(s);yv=int(cy[s]);xv=int(cx[s]);zvv=float(zv_all[s])
   rs=set()
   for dy in(-1,0,1):
    for dx in(-1,0,1):
     if dy==0 and dx==0:continue
     t=int(idx[yv+1+dy,xv+1+dx])
     if t>=0 and ins[t]:rs.add(find(t))
   if not rs:
    nid=len(nodes);nodes.append(dict(id=nid,kind='leaf',form=zvv,top=None,children=[],parent=None,own=[s]));par[s]=s;r2n[s]=nid
   elif len(rs)==1:
    r=rs.pop();par[s]=r;nodes[r2n[r]]['own'].append(s)
   else:
    roots=sorted(rs);ch=sorted({r2n[r] for r in roots})
    nid=len(nodes);nodes.append(dict(id=nid,kind='internal',form=zvv,top=None,children=ch,parent=None,own=[s]))
    for c in ch:nodes[c]['top']=zvv;nodes[c]['parent']=nid
    rr=roots[0]
    for r in roots[1:]:par[r]=rr;del r2n[r]
    del r2n[rr];par[s]=rr;r2n[rr]=nid
   ins[s]=True;idx[yv+1,xv+1]=s
  rootid=r2n[find(0)];spill=float(rec['spill_height_m']);nodes[rootid]['top']=spill
  regioncells={};subids={}
  def gather(nid):
   res=list(nodes[nid]['own']);ids=[nid]
   for c in nodes[nid]['children']:
    gather(c);res+=regioncells[c];ids+=subids[c]
   regioncells[nid]=res;subids[nid]=ids
  gather(rootid)
  owner=np.full(ncell,-1)
  for nd in nodes:
   for s in nd['own']:owner[s]=nd['id']
  for nd in nodes:
   reg=np.array(regioncells[nd['id']]);rz=zv_all[reg];ra=av_all[reg]
   form=nd['form'];top=nd['top'];base=float(np.sum(np.maximum(0.,form-rz)*ra))
   lev=[form];vol=[0.]
   for h in np.linspace(form,top,17)[1:]:
    v=float(np.sum(np.maximum(0.,h-rz)*ra))-base
    if v>vol[-1]+1e-9 and h>lev[-1]+1e-9:lev.append(float(h));vol.append(v)
   nd['degenerate']=len(lev)<2;nd['cap']=vol[-1]
   ext=np.arange(1,9)*0.25
   nd['levE']=np.r_[lev,top+ext];nd['volE']=np.r_[vol,vol[-1]+ext*float(ra.sum())]
  for nd in nodes:nd['subcap']=float(sum(nodes[k]['cap'] for k in subids[nd['id']]))
  subform={nd['id']:min(nodes[k]['form'] for k in subids[nd['id']]) for nd in nodes}
  for nd in nodes:
   if nd['kind']!='internal':continue
   subl=np.full(ncell,-1)
   for k,c in enumerate(nd['children']):subl[np.array(regioncells[c])]=k
   cnt=0
   for s in regioncells[nd['id']]:
    if zv_all[s]>nd['form']+0.01:continue
    seen=set()
    if subl[s]>=0:seen.add(int(subl[s]))
    yv,xv=int(cy[s]),int(cx[s])
    for dy in(-1,0,1):
     for dx in(-1,0,1):
      t=int(idx[yv+1+dy,xv+1+dx])
      if t>=0 and subl[t]>=0:seen.add(int(subl[t]))
    if len(seen)>=2:cnt+=1
   nd['saddle_width_m']=max(cnt,1)*cellw
  for nd in nodes:
   nd['width']=nodes[nd['parent']]['saddle_width_m'] if nd['parent'] is not None else max(rec['sill_contacts'],1)*cellw
  leafin={}
  tm=utcomp==lab
  for t,rowv in zip(ut[tm],tin[tm]):
   ly=int(t)//W-ylo;lx=int(t)%W-xlo;s=int(idx[ly+1,lx+1]);nid=int(owner[s])
   while nodes[nid]['kind']!='leaf':nid=min(nodes[nid]['children'],key=lambda c:subform[c])
   leafin[nid]=leafin.get(nid,np.zeros(16))+rowv
  for t,ph in leaf_extra.items():
   if t<0:
    nid=min((nd['id'] for nd in nodes if nd['kind']=='leaf'),key=lambda k:subform[k])
   else:
    ly=int(t)//W-ylo;lx=int(t)%W-xlo;s=int(idx[ly+1,lx+1]);nid=int(owner[s])
    while nodes[nid]['kind']!='leaf':nid=min(nodes[nid]['children'],key=lambda c:subform[c])
   leafin[nid]=leafin.get(nid,np.zeros(16))+ph
  leafsum={}
  def lsum(nid):
   v=leafin.get(nid,z16).copy() if nodes[nid]['kind']=='leaf' else np.zeros(16)
   for c in nodes[nid]['children']:v=v+lsum(c)
   leafsum[nid]=v;return v
  lsum(rootid)
  state={nd['id']:0. for nd in nodes};hists={}
  def chist(val,lev):return dict(outflow_m3=np.zeros(16),storage_m3=np.full(17,float(val)),level_m=np.full(17,float(lev)),unmet_loss_m3=np.zeros(16))
  def kern(nd,inflow,s0):
   calls[0]+=1
   if calls[0]>150000:raise Budget('window kernel-call budget')
   if nd['degenerate']:
    h=chist(0.,nd['form']);h['outflow_m3']=np.maximum(inflow,0.);h['unmet_loss_m3']=np.maximum(-inflow,0.)
    return h
   s0=min(max(float(s0),0.),float(nd['volE'][-1]))
   h,_=R.qualify_transient_level_pool(nd['levE'],nd['volE'],inflow,year_s,sill_m=nd['top'],outlet_width_m=nd['width'],coefficient_m05_per_s=1.7,initial_storage_m3=s0,substeps=24,connected_pool_verified=True)
   return h
  def solve(nid,extra):
   nd=nodes[nid]
   if nd['kind']=='leaf':
    h=kern(nd,leafin.get(nid,z16)+extra,state[nid]);state[nid]=float(h['storage_m3'][-1]);hists[nid]=h
    return h['outflow_m3'].copy()
   ch=nd['children'];deep=min(ch,key=lambda c:subform[c])
   merged=state[nid]>1e-9;over={};snap=None
   if not merged:
    snap={k:state[k] for k in subids[nid]};exch={c:z16 for c in ch};prevtot=None;cache={c:{} for c in ch}
    for it in range(5):
     try:
      for c in ch:
       inp=(extra if c==deep else z16)+exch[c];key=inp.tobytes()
       hit=cache[c].get(key)
       if hit is None:
        for k in subids[c]:state[k]=snap[k]
        ov=solve(c,inp)
        hit=(ov,{k:state[k] for k in subids[c]},{k:hists[k] for k in subids[c]})
        cache[c][key]=hit
       else:
        for k,v in hit[1].items():state[k]=v
        hists.update(hit[2])
       over[c]=hit[0]
     except ValueError:
      merged=True;break
     tot=float(sum(o.sum() for o in over.values()))
     spl=sum(1 for c in ch if float(over[c].sum())>1e-6)
     if spl>=2:merged=True;break
     if tot<=1e-9:break
     if prevtot is not None and tot<=prevtot*1.001+1e-9:break
     prevtot=tot
     for c in ch:
      e=np.zeros(16)
      for o in ch:
       if o!=c and o in over:e=e+over[o]
      exch[c]=e
   if merged:
    if snap is not None:
     for k,v in snap.items():state[k]=v
    totin=leafsum[nid]+extra
    refill=float(sum(nodes[c]['subcap'] for c in ch)-sum(state[k] for c in ch for k in subids[c]))
    pos=float(totin[totin>0].sum())
    if pos<=refill+1e-9 and state[nid]<=1e-9:
     left=pos
     for k in sorted((k for c in ch for k in subids[c]),key=lambda k:nodes[k]['form']):
      add=min(left,nodes[k]['cap']-state[k]);state[k]+=add;left-=add
      hists[k]=chist(state[k],nodes[k]['levE'][0])
     state[nid]=0.;hists[nid]=chist(0.,nd['form'])
     return z16.copy()
    factor=max(0.,1.-refill/pos) if pos>0 else 0.
    inflowP=np.where(totin>0,totin*factor,totin)
    for c in ch:
     for k in subids[c]:state[k]=nodes[k]['cap'];hists[k]=chist(nodes[k]['cap'],nodes[k]['top'] if not nodes[k]['degenerate'] else nodes[k]['form'])
    h=kern(nd,inflowP,state[nid]);state[nid]=float(h['storage_m3'][-1]);hists[nid]=h
    return h['outflow_m3'].copy()
   state[nid]=0.;hists[nid]=chist(0.,nd['form'])
   return z16.copy()
  allids=[nd['id'] for nd in nodes];rootover=z16;years=0;prev={k:0. for k in allids}
  for yr in range(N_YEARS):
   prev={k:state[k] for k in allids}
   rootover=solve(rootid,z16);years=yr+1
   if yr>0 and all(abs(state[k]-prev[k])<=max(1e-3,1e-4*abs(state[k])) for k in allids):break
  Stot=np.zeros(16);un=0.
  for k in allids:Stot+=hists[k]['storage_m3'][1:];un+=float(hists[k]['unmet_loss_m3'].sum())
  return dict(outflow=rootover.copy(),minS=float(Stot.min()),maxS=float(Stot.max()),unmet=un,dS=float(sum(state.values())-sum(prev.values())),years=years)
 single={r['label']:r for r in read(ev/'receiving_fit_water_interpretation_20261109/WATER_INTERPRETATION.json')['results']}
 multiset={r['label'] for r in dg['components'] if not r.get('stage_connected',False)}
 cls={};recout=[];unresolved=[]
 for lab in order:
  rec=recs[lab];inc=incoming[lab]
  upin=np.zeros(16)
  for ph in inc.values():upin=upin+ph
  q=dict(label=lab,annual_catchment_m3=single[lab]['annual_inflow_m3'],annual_upstream_m3=float(upin.sum()),upstream_sources=len(inc),destinations=[[list(k),w] for k,w in dests[lab]])
  base=calls[0]
  try:
   if lab==OPEN57:
    q['class']='unresolved_budget';unresolved.append(lab);to_unresolved+=float(max(upin.sum(),0.))+max(single[lab]['annual_inflow_m3'],0.)
    recout.append(q);cls[q['class']]=cls.get(q['class'],0)+1;continue
   if lab in multiset:
    tm=utcomp==lab;cin=tin[tm].sum(0)
    r_=solve_multi(lab,rec,inc)
   else:
    cv=curve(rec)
    tm=utcomp==lab;cin=tin[tm].sum(0)
    if cv is None:
     r_=dict(outflow=np.maximum(cin+upin,0.),minS=0.,maxS=0.,unmet=float(np.maximum(-(cin+upin),0.).sum()),dS=0.,years=1)
     q['degenerate']=True
    else:
     lev,vol,spill=cv
     r_=solve_pool(lev,vol,cin+upin,spill,max(rec['sill_contacts'],1)*cellw)
  except ValueError as e:
   q['class']='exceeds_stage_coverage';q['error']=str(e)[:120];unresolved.append(lab)
   recout.append(q);cls[q['class']]=cls.get(q['class'],0)+1;continue
  except Budget as e:
   q['class']='unresolved_budget';q['error']=str(e)[:120];unresolved.append(lab)
   recout.append(q);cls[q['class']]=cls.get(q['class'],0)+1;continue
  of=r_['outflow'];q.update(annual_outflow_m3=float(of.sum()),minimum_storage_m3=r_['minS'],maximum_storage_m3=r_['maxS'],annual_unmet_m3=r_['unmet'],annual_dS_m3=r_['dS'],years=r_['years'],kernel_calls=calls[0]-base)
  if r_['maxS']<1e-6 and float(of.sum())<=1e-6:q['class']='dry'
  elif r_['minS']>1e-9:q['class']='perennial_spilling' if float(of.sum())>1e-6 else 'perennial_closed'
  else:q['class']='seasonal'
  cls[q['class']]=cls.get(q['class'],0)+1
  for key,wgt in dests[lab]:
   d,t=key
   if d=='EDGE':to_edge=to_edge+of*wgt
   elif d=='UNOWNED':to_unowned=to_unowned+of*wgt
   else:incoming[d][t]=incoming[d].get(t,z16)+of*wgt
  recout.append(q)
 for lab in cyclic:
  q={'label':lab,'class':'unresolved_cycle','annual_catchment_m3':single[lab]['annual_inflow_m3']}
  recout.append(q);cls['unresolved_cycle']=cls.get('unresolved_cycle',0)+1;unresolved.append(lab)
 dep57=sorted(adj.get(OPEN57,[]))
 # System mass balance over the final periodic years. The kernel's unmet
 # loss is unsatisfied evaporative demand, a phantom INPUT in conservation
 # terms: inflow + unmet = outflow + dS per solve. dS is near zero at
 # periodicity; the residual is reported, not hidden.
 tot_edge=float(to_edge.sum())+float(edge_direct.sum())
 solved=[q for q in recout if 'annual_outflow_m3' in q]
 solved_in=sum(q['annual_catchment_m3']+q['annual_upstream_m3']+q['annual_unmet_m3'] for q in solved)
 solved_out=sum(q['annual_outflow_m3']+q.get('annual_dS_m3',0.) for q in solved)
 sys_residual=solved_in-solved_out
 # Boundary and external obligations (explicit unknowns, not invented flow).
 bank=np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz')
 nyx=np.rint(bank['target_local_yx']).astype(int)
 upstream_entry=dict(node=0,local_yx=[int(nyx[0,0]),int(nyx[0,1])],distance_to_window_edge_cells=int(min(nyx[0,0],nyx[0,1],z.shape[0]-1-nyx[0,0],z.shape[1]-1-nyx[0,1])))
 br=np.zeros(z.shape,bool);br[0,:]=br[-1,:]=True;br[:,0]=br[:,-1]=True
 bcells=br&valid;bterm=labels.ravel()[terminals[bcells]]
 bcomps=sorted(set(int(v) for v in bterm if v>0))
 classes_after={}
 for q in recout:classes_after[q['class']]=classes_after.get(q['class'],0)+1
 report=dict(status='CONNECTED_CASCADE_DISPOSITION_R2_NOT_ACCEPTANCE',fit_sha256=fr['payload_sha256'],transient_kernel_sha256=sha(R.__file__),
  fixtures=fx,components=ncomp,topological=len(order),cyclic=cyclic,no_exit=no_exit,seed_mode=seed_mode,
  flood_depth_match='priority-flood water level reproduces the saved spill-depth field on all labeled cells within 1e-6 m',
  classes_after_cascade=classes_after,unresolved=unresolved,component_57_dependents=dep57,
  edge_direct_annual_m3=float(edge_direct.sum()),edge_via_pools_annual_m3=float(to_edge.sum()),edge_total_annual_m3=tot_edge,
  unowned_outflow_annual_m3=float(to_unowned.sum()),
  delivered_to_unresolved_annual_m3=to_unresolved,
  solved_system_in_m3=solved_in,solved_system_out_m3=solved_out,solved_system_residual_m3=sys_residual,
  residual_note='inflow + unmet evaporative demand = outflow + periodic dS per solve; the system residual aggregates multi-pool composition bookkeeping (wet-start refill deductions) and periodic carryover, and is reported, not hidden. Every transfer is delivered exactly once by construction and verified by the fixtures.',
  external_obligations=dict(
   upstream_course_entry=upstream_entry,
   boundary_catchment_components=bcomps,
   open_downstream_footprint='bank nodes 389-393; the recorded not-an-outlet end; onward receiving water identity beyond the window is unproven',
   external_inflow='No inflow from outside the window is represented; the authored course carries real upstream water whose magnitude needs upstream support. This is a failure of admission for whole-unit acceptance, stated, not zero-filled.'),
  terrain_attempts=0,layouts=0,
  limitations=['One-pass topological propagation at annual periodicity: upstream overflow phases from the final periodic year are delivered downstream in the same phase; storage initial conditions are not co-cycled across components.','Component 57 stays budget-bounded; water delivered toward it is recorded as delivered-to-unresolved, and its own overflow is an explicit unknown for its dependents.','All prior hierarchy and single-pool approximations (wet-start merged regime, 2 m column extensions, saddle-contact widths, 1.7 weir coefficient) carry over.','Disposition evidence only; pond, lake and drainage acceptance stay with the author and the scientific gates.'])
 save('CASCADE_DISPOSITION.json',dict(status=report['status'],results=recout))
 save('READBACK.json',report)
 print(json.dumps({k:report[k] for k in ('status','classes_after_cascade','cyclic','no_exit','unresolved','edge_total_annual_m3','solved_system_residual_m3','delivered_to_unresolved_annual_m3')}),flush=True)
 print(json.dumps(dict(total_kernel_calls=calls[0],boundary_components=len(bcomps))),flush=True)
