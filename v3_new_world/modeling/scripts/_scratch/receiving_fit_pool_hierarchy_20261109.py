"""Pool-merge hierarchy for the 73 multi-part-stage depressions and their water.
REUSE CHECK: the saved r5 surface and depression labels from
receiving_fit_surface_checks_20261109; the accepted L8 native forcing exactly
as receiving_fit_water_interpretation_20261109; the qualified transient
level-pool kernel (route v4, d05a9d7f...) composed per verified hierarchy
node (fill-spill-merge), never a new water solver. Hierarchy and disposition
evidence only: no terrain change, no pond/lake/drainage acceptance, no
attempt, no layout.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time
import numpy as np
from scipy import ndimage
class Budget(Exception):pass
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_fit_pool_hierarchy_20261109';work=ev/'_w_rfph_20261109';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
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
 fit=ev/'receiving_join_fit_20261108_r5';fr=read(fit/'READBACK.json');fi=read(fit/'INPUTS.json')
 checks=ev/'receiving_fit_surface_checks_20261109';srep=read(checks/'READBACK.json');dg=read(checks/'DEPRESSION_GEOMETRY.json')
 wi=ev/'receiving_fit_water_interpretation_20261109';wrep=read(wi/'READBACK.json');prior=read(wi/'WATER_INTERPRETATION.json')['results']
 assert sha(fit/'fitted.npz')==fr['payload_sha256']==srep['fit_sha256'] and sha(checks/'depressions.npz')==srep['depressions_sha256']
 assert sha(R.__file__)=='d05a9d7f9693858ad1457385dc8ae3635e980891d9606536454a03d312df98dd'==wrep['transient_kernel_sha256']
 with np.load(fit/'fitted.npz') as f:z=f['height_m'];valid=f['valid']
 with np.load(fit/'raw_routing.npz') as f:terminals=f['terminals'];edge=f['edge']
 with np.load(checks/'depressions.npz') as f:labels=f['labels'];depth=f['spill_depth_m']
 frame=read(ev/'production_single_support_20261103/READBACK.json')['frame'];y0,y1,x0,x1=fi['window_yxyx'];W=z.shape[1]
 geom=G.sheet_geom('lp',frame=frame);yy,xx=np.meshgrid(np.arange(y0,y1,dtype=float),np.arange(x0,x1,dtype=float),indexing='ij')
 plat,plon,area_km2=geom.forward_cells(yy.ravel(),xx.ravel());area=(area_km2*1e6).reshape(z.shape)
 plat=plat.reshape(z.shape);plon=plon.reshape(z.shape)
 # Forcing, exactly the accepted native convention (as the 20261109 run).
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
 uw=(uk%2).astype(bool);b=(uk//2)%NBn+bmin;cell=(uk//2)//NBn;ci=cell//Cc;cj=cell%Cc;zb=(b+0.5)*BAND_M
 Pmm=(Pr[:,ci,cj].T*H.PHASE_D/360.0).astype(np.float32).copy()
 Tb=(Tc[:,ci,cj].T-LAPSE*(zb-np.maximum(Ec[ci,cj],0.0))[:,None]).astype(np.float32).copy()
 Ra=Ra_lat[:,ci].T.astype(np.float32).copy()
 run,aet,pet,swe,gl=H.bucket(Pmm,Tb,Ra,Pa[ci,cj],zb,uw,N_YEARS)
 runoff=np.zeros((npx,16),np.float64)
 for k,(_,_,w) in enumerate(corners):runoff+=w[:,None]*run[inv[k]]
 runoff_m3=runoff*(area[sel][:,None]*1e-3)
 # Per-terminal inflow for the unqualified components only.
 recs={r['label']:r for r in dg['components']};bad=sorted(r['label'] for r in dg['components'] if not r.get('stage_connected',False))
 priorof={r['label']:r for r in prior};assert all(priorof[l]['class']=='hierarchy_unqualified' for l in bad) and len(bad)==73
 term=terminals[sel];tcomp=labels.ravel()[term];tedge=edge.ravel()[term]
 badset=np.isin(tcomp,bad)&~tedge
 ut,tinv=np.unique(term[badset],return_inverse=True);tin=np.zeros((ut.size,16))
 for p in range(16):tin[:,p]=np.bincount(tinv,weights=runoff_m3[badset,p],minlength=ut.size)
 utcomp=labels.ravel()[ut]
 cellw=float(np.sqrt(np.median(area[sel])));year_s=np.full(16,H.PHASE_D*86400.0);z16=np.zeros(16)
 objs=ndimage.find_objects(labels)
 node_global=np.zeros(z.shape,np.int32);gid0=0
 bank=np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz')
 nyx=np.rint(bank['target_local_yx']).astype(int)
 nyx[:,0]=np.clip(nyx[:,0],0,z.shape[0]-1);nyx[:,1]=np.clip(nyx[:,1],0,z.shape[1]-1)
 course_labels=set(int(v) for v in labels[nyx[:,0],nyx[:,1]] if v>0)
 def chist(val,lev):return dict(outflow_m3=np.zeros(16),storage_m3=np.full(17,float(val)),level_m=np.full(17,float(lev)),unmet_loss_m3=np.zeros(16))
 hout=[];wout=[];cls={'dry':0,'seasonal':0,'perennial_closed':0,'perennial_spilling':0,'exceeds_stage_coverage':0}
 tot_calls=0;tot_merged_years=0;tot_fallback=0;wet_add=0.;stor_add=0.
 for lab in bad:
  rec=recs[lab];sl=objs[lab-1]
  ylo,xlo=sl[0].start,sl[1].start
  m=labels[sl]==lab;zc=z[sl].astype(float);ac=area[sl]
  cy,cx=np.nonzero(m);ncell=cy.size;zv_all=zc[cy,cx];av_all=ac[cy,cx]
  # Merge tree by rising-level union-find flooding inside the component.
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
    nid=len(nodes);nodes.append(dict(id=nid,kind='leaf',form=zvv,top=None,children=[],parent=None,own=[s]))
    par[s]=s;r2n[s]=nid
   elif len(rs)==1:
    r=rs.pop();par[s]=r;nodes[r2n[r]]['own'].append(s)
   else:
    roots=sorted(rs);ch=sorted({r2n[r] for r in roots});assert len(ch)==len(roots)
    nid=len(nodes);nodes.append(dict(id=nid,kind='internal',form=zvv,top=None,children=ch,parent=None,own=[s]))
    for c in ch:nodes[c]['top']=zvv;nodes[c]['parent']=nid
    rr=roots[0]
    for r in roots[1:]:par[r]=rr;del r2n[r]
    del r2n[rr];par[s]=rr;r2n[rr]=nid
   ins[s]=True;idx[yv+1,xv+1]=s
  rootid=r2n[find(0)];spill=float(rec['spill_height_m']);nodes[rootid]['top']=spill
  leaves=[n['id'] for n in nodes if n['kind']=='leaf'];assert len(leaves)>=2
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
  assert (owner>=0).all()
  # Per-node slab stage tables (baselined at the formation level), verified
  # connected at every represented stage; a 2 m column extension gives the
  # saddle weir transient head room.
  maxparts=0;capsum=0.
  for nd in nodes:
   reg=np.array(regioncells[nd['id']]);rz=zv_all[reg];ra=av_all[reg]
   form=nd['form'];top=nd['top'];base=float(np.sum(np.maximum(0.,form-rz)*ra))
   lev=[form];vol=[0.]
   for h in np.linspace(form,top,17)[1:]:
    v=float(np.sum(np.maximum(0.,h-rz)*ra))-base
    if v>vol[-1]+1e-9 and h>lev[-1]+1e-9:lev.append(float(h));vol.append(v)
   nd['degenerate']=len(lev)<2;nd['cap']=vol[-1];capsum+=vol[-1]
   Rm=np.zeros(m.shape,bool);Rm[cy[reg],cx[reg]]=True
   parts=[int(ndimage.label(Rm&(zc<h),NB8)[1]) for h in lev[1:]]
   nd['max_parts']=max(parts) if parts else 0;maxparts=max(maxparts,nd['max_parts'])
   assert nd['max_parts']<=1
   ext=np.arange(1,9)*0.25
   nd['levE']=np.r_[lev,top+ext];nd['volE']=np.r_[vol,vol[-1]+ext*float(ra.sum())]
   nd['region_area_m2']=float(ra.sum());nd['subcap']=None
  delta=abs(capsum-rec['capacity_to_spill_m3']);assert delta<=max(1e-3*capsum,0.5),(lab,capsum,rec['capacity_to_spill_m3'])
  for nd in nodes:nd['subcap']=float(sum(nodes[k]['cap'] for k in subids[nd['id']]))
  subform={nd['id']:min(nodes[k]['form'] for k in subids[nd['id']]) for nd in nodes}
  # Saddle widths; a node's outflow width is its parent's saddle width.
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
   nd['saddle_cells']=cnt;nd['saddle_width_m']=max(cnt,1)*cellw
  for nd in nodes:
   nd['width']=nodes[nd['parent']]['saddle_width_m'] if nd['parent'] is not None else max(rec['sill_contacts'],1)*cellw
  # Terminal inflow onto leaves (internal-node terminals go to the deepest leaf).
  leafin={};reassigned=0
  tm=utcomp==lab
  for t,row in zip(ut[tm],tin[tm]):
   ly=int(t)//W-ylo;lx=int(t)%W-xlo;s=int(idx[ly+1,lx+1]);assert s>=0
   nid=int(owner[s])
   while nodes[nid]['kind']!='leaf':
    nid=min(nodes[nid]['children'],key=lambda c:subform[c]);reassigned+=1
   leafin[nid]=leafin.get(nid,np.zeros(16))+row
  leafsum={}
  def lsum(nid):
   v=leafin.get(nid,z16).copy() if nodes[nid]['kind']=='leaf' else np.zeros(16)
   for c in nodes[nid]['children']:v=v+lsum(c)
   leafsum[nid]=v;return v
  lsum(rootid)
  aprior=priorof[lab]['annual_inflow_m3'];anow=float(leafsum[rootid].sum())
  assert abs(anow-aprior)<=max(1e-6*abs(aprior),1e-6),(lab,anow,aprior)
  # Fill-spill-merge yearly solve composed from the qualified kernel.
  state={nd['id']:0. for nd in nodes};hists={};calls=[0];merged_years=[0];fallback=[0];t0=time.time()
  def kern(nd,inflow,s0):
   calls[0]+=1
   if calls[0]>60000:raise Budget('component kernel-call budget')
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
    snap={k:state[k] for k in subids[nid]};exch={c:z16 for c in ch};prevtot=None
    cache={c:{} for c in ch}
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
        ends,hs=hit[1],hit[2]
        for k,v in ends.items():state[k]=v
        hists.update(hs)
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
    merged_years[0]+=1
    if snap is not None:
     for k,v in snap.items():state[k]=v
    totin=leafsum[nid]+extra
    refill=float(sum(nd2['subcap'] for nd2 in (nodes[c] for c in ch))-sum(state[k] for c in ch for k in subids[c]))
    pos=float(totin[totin>0].sum())
    if pos<=refill+1e-9 and state[nid]<=1e-9:
     # Cannot sustain a merged pool: book the positive inflow as a partial
     # refill of the children slabs, deepest first (declared bookkeeping).
     fallback[0]+=1;left=pos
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
  allids=[nd['id'] for nd in nodes];q=dict(label=lab,cells=ncell,leaves=len(leaves),internal=len(nodes)-len(leaves),maximum_depth_m=rec['maximum_depth_m'],annual_inflow_m3=anow,terminals=int(tm.sum()),terminals_reassigned=reassigned)
  try:
   years=0;rootover=z16
   for yr in range(N_YEARS):
    prev={k:state[k] for k in allids}
    rootover=solve(rootid,z16);years=yr+1
    if yr>0 and all(abs(state[k]-prev[k])<=max(1e-3,1e-4*abs(state[k])) for k in allids):break
   Stot=np.zeros(16)
   for k in allids:Stot+=hists[k]['storage_m3'][1:]
   minS=float(Stot.min());maxS=float(Stot.max());outf=float(rootover.sum())
   q.update(years_to_periodic=years,minimum_storage_m3=minS,maximum_storage_m3=maxS,annual_outflow_m3=outf,merged_years=merged_years[0],partial_refill_years=fallback[0],kernel_calls=calls[0])
   if maxS<1e-6:q['class']='dry'
   elif minS>1e-9:q['class']='perennial_spilling' if outf>1e-6 else 'perennial_closed'
   else:q['class']='seasonal'
   if q['class'].startswith('perennial'):
    wa=0.
    for p in range(16):
     for k in allids:
      ndk=nodes[k]
      if hists[k]['storage_m3'][p+1]<=1e-9:continue
      pid=ndk['parent']
      if pid is not None and hists[pid]['storage_m3'][p+1]>1e-9:continue
      levp=float(hists[k]['level_m'][p+1]);reg=np.array(regioncells[k])
      wa+=float(av_all[reg][zv_all[reg]<levp].sum())
    q['mean_wet_area_m2']=wa/16.;wet_add+=wa/16.;stor_add+=float(Stot.mean())
  except ValueError as e:
   q['class']='exceeds_stage_coverage';q['error']=str(e)[:160]
  except Budget as e:
   q['class']='solver_budget_exceeded';q['error']=str(e)[:160]
  cls.setdefault(q['class'],0)
  cls[q['class']]+=1;wout.append(q);tot_calls+=calls[0];tot_merged_years+=merged_years[0];tot_fallback+=fallback[0]
  print(json.dumps(dict(label=lab,cells=ncell,leaves=len(leaves),cls=q['class'],calls=calls[0],sec=round(time.time()-t0,2))),flush=True)
  # Hierarchy record and the global node-id map.
  hrec=dict(label=lab,spill_height_m=spill,capacity_m3=capsum,capacity_identity_delta_m3=delta,leaves=len(leaves),nodes=[])
  for nd in nodes:
   hrec['nodes'].append(dict(id=gid0+nd['id'],local_id=nd['id'],kind=nd['kind'],parent=None if nd['parent'] is None else gid0+nd['parent'],children=[gid0+c for c in nd['children']],form_m=nd['form'],top_m=nd['top'],own_cells=len(nd['own']),region_cells=len(regioncells[nd['id']]),region_area_m2=nd['region_area_m2'],slab_capacity_m3=nd['cap'],subtree_capacity_m3=nd['subcap'],outflow_width_m=nd['width'],saddle_cells=nd.get('saddle_cells'),degenerate=nd['degenerate'],stage_parts_maximum=nd['max_parts'],stage_connected_verified=nd['max_parts']<=1))
  hout.append(hrec)
  gg=np.zeros(ncell,np.int64)
  for s in range(ncell):gg[s]=gid0+owner[s]+1
  node_global[sl][cy,cx]=gg.astype(np.int32)
  gid0+=len(nodes)
 with (out/'hierarchy.npz').open('xb') as f:np.savez_compressed(f,node_id=node_global,window_yxyx=np.array([y0,y1,x0,x1]));f.flush();os.fsync(f.fileno())
 save('HIERARCHY.json',dict(status='POOL_MERGE_HIERARCHY_VERIFIED_NOT_ACCEPTANCE',components=hout,total_nodes=gid0))
 save('WATER_HIERARCHY.json',dict(status='HIERARCHY_WATER_SOLVE_FORCING_BOUND_NOT_ACCEPTANCE',results=wout))
 # Combined window classification: the prior 391 plus the 73 solved here.
 combined={r['label']:r['class'] for r in prior if r['class']!='hierarchy_unqualified'}
 for q in wout:combined[q['label']]=q['class']
 assert len(combined)==464
 allcls={}
 for v in combined.values():allcls[v]=allcls.get(v,0)+1
 course_cls={str(l):combined[l] for l in sorted(course_labels)}
 report=dict(status='POOL_HIERARCHY_SOLVED_WINDOW_CLASSIFICATION_COMPLETE_NOT_ACCEPTANCE',fit_sha256=fr['payload_sha256'],transient_kernel_sha256=sha(R.__file__),climate=[dict(name=mm['name'],version=mm['version'],sha256=mm['sha256']) for mm in (a2m,prm)],components_solved=len(bad),hierarchy_classes=cls,combined_window_classes=allcls,total_nodes=gid0,total_kernel_calls=tot_calls,merged_pool_years=tot_merged_years,partial_refill_years=tot_fallback,added_perennial_mean_wet_area_m2=wet_add,added_perennial_mean_storage_m3=stor_add,course_pool_classes=course_cls,terrain_attempts=0,layouts=0,
  limitations=['Quasi-static fill-spill-merge composition: saddle overflow is exchanged within the same phase with no intra-phase routing delay; the exchange is capped at 5 iterations per node-year with per-input child caching, two or more simultaneously spilling children engage the merged regime, and a 60,000 kernel-call budget per component bounds the composition.','Merged-regime years hold the below-saddle storage full (wet-start); the children refill volume is deducted proportionally from the positive inflow phases, and merged-pool drawdown below the saddle within a year is not represented.','Transient weir head above each saddle uses a 2 m column extension of the node region; external inflow and carried releases enter a subtree at its deepest leaf.','Outlet widths come from measured saddle/sill contacts with the legacy 1.7 weir coefficient; site/class calibration remains open.','Window-local disposition evidence; pond, lake and drainage acceptance stay with the author and the scientific gates.'])
 save('READBACK.json',report)
 print(json.dumps({k:report[k] for k in ('status','hierarchy_classes','combined_window_classes','total_nodes','total_kernel_calls','merged_pool_years','partial_refill_years','added_perennial_mean_wet_area_m2')}),flush=True)
