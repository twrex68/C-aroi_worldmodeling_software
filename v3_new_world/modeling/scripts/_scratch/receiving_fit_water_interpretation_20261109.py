"""Forcing-bound flat-reach/water interpretation of the saved r5 depressions.
REUSE CHECK: the accepted L8 native forcing convention (c1_l8_route_sheet_v16
corner blend, 50 m bands, lapse 6.5 K/km, H.bucket 15 years) on the approved
frozen climate via its loader; the qualified transient level-pool kernel
(route v4, d05a9d7f...) now bound to actual window catchments and the r5
stage-storage curves from the saved surface checks. Interpretation evidence
only: no terrain change, no pond acceptance, no world routing, no attempt.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_fit_water_interpretation_20261109';work=ev/'_w_rfwi_20261109';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import cearoi_s12_sheet_geom_v3 as G
 import cearoi_climate_loader_v1 as CL
 import cearoi_hydro_v2 as H
 import cearoi_route_v4 as R
 import c1_greenhouse_tunes_v1 as EBM
 S0=EBM.S0_CEAROI*1.002;LAPSE=6.5e-3;BAND_M=50.0;N_YEARS=15
 fit=ev/'receiving_join_fit_20261108_r5';fr=read(fit/'READBACK.json');fi=read(fit/'INPUTS.json')
 checks=ev/'receiving_fit_surface_checks_20261109';srep=read(checks/'READBACK.json');dg=read(checks/'DEPRESSION_GEOMETRY.json')
 assert sha(fit/'fitted.npz')==fr['payload_sha256']==srep['fit_sha256'] and sha(checks/'depressions.npz')==srep['depressions_sha256']
 assert sha(R.__file__)=='d05a9d7f9693858ad1457385dc8ae3635e980891d9606536454a03d312df98dd'
 with np.load(fit/'fitted.npz') as f:z=f['height_m'];valid=f['valid']
 with np.load(fit/'raw_routing.npz') as f:terminals=f['terminals'];edge=f['edge']
 with np.load(checks/'depressions.npz') as f:labels=f['labels'];depth=f['spill_depth_m']
 frame=read(ev/'production_single_support_20261103/READBACK.json')['frame'];y0,y1,x0,x1=fi['window_yxyx']
 geom=G.sheet_geom('lp',frame=frame);yy,xx=np.meshgrid(np.arange(y0,y1,dtype=float),np.arange(x0,x1,dtype=float),indexing='ij')
 plat,plon,area_km2=geom.forward_cells(yy.ravel(),xx.ravel());area=(area_km2*1e6).reshape(z.shape)
 plat=plat.reshape(z.shape);plon=plon.reshape(z.shape)
 # Forcing on the window cells, following the accepted native convention.
 A2,a2m=CL.load('air2d',purpose='solve',expect_keys=['T_surface_phases','elev','land','lat'])
 PR,prm=CL.load('precip',purpose='solve',expect_keys=['P_rate_phases','P_rate_annual','lat'])
 Tc=A2['T_surface_phases'].astype(np.float32);Ec=A2['elev'].astype(np.float64);latc=A2['lat'].astype(np.float64)
 Pr=PR['P_rate_phases'].astype(np.float32);Pa=PR['P_rate_annual'].astype(np.float64)
 Rc,Cc=Ec.shape;assert np.all(np.diff(latc)>0) or np.all(np.diff(latc)<0)
 Ra_lat=H.toa_phase_mean(latc,S0)
 sel=valid;ly,lx=np.nonzero(sel);npx=ly.size
 pla=plat[sel];plo=plon[sel];zp=z[sel];wat=(depth>1e-7)[sel]
 fr_=np.interp(pla,latc,np.arange(Rc)) if latc[0]<latc[-1] else np.interp(-pla,-latc,np.arange(Rc))
 fcol=(plo%360.0)/(360.0/Cc)
 i0=np.clip(np.floor(fr_).astype(np.int64),0,Rc-2);wr=np.clip(fr_-i0,0,1)
 j0=np.floor(fcol).astype(np.int64)%Cc;wc=fcol-np.floor(fcol);j1=(j0+1)%Cc
 band=np.floor(zp/BAND_M).astype(np.int64);bmin=int(band.min());NB=int(band.max())-bmin+1
 corners=[(i0,j0,(1-wr)*(1-wc)),(i0,j1,(1-wr)*wc),(i0+1,j0,wr*(1-wc)),(i0+1,j1,wr*wc)]
 keys=np.concatenate([((ci*Cc+cj)*NB+(band-bmin))*2+wat.astype(np.int64) for ci,cj,_ in corners])
 uk,inv=np.unique(keys,return_inverse=True);inv=inv.reshape(4,npx)
 uw=(uk%2).astype(bool);b=(uk//2)%NB+bmin;cell=(uk//2)//NB;ci=cell//Cc;cj=cell%Cc;zb=(b+0.5)*BAND_M
 Pmm=(Pr[:,ci,cj].T*H.PHASE_D/360.0).astype(np.float32).copy()
 Tb=(Tc[:,ci,cj].T-LAPSE*(zb-np.maximum(Ec[ci,cj],0.0))[:,None]).astype(np.float32).copy()
 Ra=Ra_lat[:,ci].T.astype(np.float32).copy()
 run,aet,pet,swe,gl=H.bucket(Pmm,Tb,Ra,Pa[ci,cj],zb,uw,N_YEARS)
 runoff=np.zeros((npx,16),np.float64)
 for k,(_,_,w) in enumerate(corners):runoff+=w[:,None]*run[inv[k]]
 runoff_m3=runoff*(area[sel][:,None]*1e-3)
 print(json.dumps(dict(forcing_combos=int(uk.size),window_mean_P_mm_yr=float((Pmm[inv[0]].sum(1)).mean()),window_mean_runoff_mm_yr=float(runoff.sum(1).mean()),water_cells=int(wat.sum()))),flush=True)
 # Catchment delivery: every valid cell already carries its terminal.
 term=terminals[sel];tin=valid.ravel()[term];assert tin.all()
 tedge=edge.ravel()[term];tcomp=labels.ravel()[term]
 stray=int(((tcomp==0)&~tedge).sum())
 ncomp=int(labels.max());inflow=np.zeros((ncomp+1,16))
 use=(tcomp>0)&~tedge
 for p in range(16):inflow[:,p]=np.bincount(tcomp[use],weights=runoff_m3[use,p],minlength=ncomp+1)
 lost=float(runoff_m3[tedge].sum())
 # Transient level-pool interpretation per component.
 recs={r['label']:r for r in dg['components']};cellw=float(np.sqrt(np.median(area[sel])))
 year_s=np.full(16,H.PHASE_D*86400.0);results=[];cls={'dry':0,'seasonal':0,'perennial_closed':0,'perennial_spilling':0,'hierarchy_unqualified':0,'exceeds_stage_coverage':0}
 wet_area=0.;wet_vol=0.
 for lab in range(1,ncomp+1):
  r=recs[lab];q=dict(label=lab,cells=r['cells'],maximum_depth_m=r['maximum_depth_m'],annual_inflow_m3=float(inflow[lab].sum()))
  if not r.get('stage_connected'):
   q['class']='hierarchy_unqualified';cls['hierarchy_unqualified']+=1;results.append(q);continue
  sc=r['storage_curve'];lev0=np.asarray(sc['level_m']);vol0=np.asarray(sc['volume_m3'])
  lev=[float(lev0[0])];vol=[0.0]
  for lv,vv in zip(lev0[1:],vol0[1:]):
   if vv>vol[-1]+1e-9 and lv>lev[-1]+1e-9:lev.append(float(lv));vol.append(float(vv))
  lev=np.asarray(lev);vol=np.asarray(vol)
  if len(lev)<2:
   q['class']='dry' if inflow[lab].sum()<=0 else 'seasonal';q['degenerate_geometry']=True;cls[q['class']]+=1;results.append(q);continue
  spill=float(lev[-1]);ext=np.arange(1,9)*0.25
  lev=np.r_[lev,spill+ext];vol=np.r_[vol,vol[-1]+ext*r['area_m2']]
  width=max(r['sill_contacts'],1)*cellw;state=0.;last=None;years=0;hist=None
  try:
   for yr in range(N_YEARS):
    hist,_=R.qualify_transient_level_pool(lev,vol,inflow[lab],year_s,sill_m=spill,outlet_width_m=width,coefficient_m05_per_s=1.7,initial_storage_m3=state,substeps=24,connected_pool_verified=True)
    state=float(hist['storage_m3'][-1]);years=yr+1
    if last is not None and abs(state-last)<=max(1e-3,1e-4*state):break
    last=state
  except ValueError as e:
   q['class']='exceeds_stage_coverage';q['error']=str(e)[:160];cls[q['class']]+=1;results.append(q);continue
  S=hist['storage_m3'];minS=float(S.min());maxS=float(S.max());outf=float(hist['outflow_m3'].sum());unmet=float(hist['unmet_loss_m3'].sum())
  q.update(years_to_periodic=years,minimum_storage_m3=minS,maximum_storage_m3=maxS,annual_outflow_m3=outf,annual_unmet_loss_m3=unmet,mean_level_m=float(np.mean(hist['level_m'])))
  if maxS<1e-6:q['class']='dry'
  elif minS>1e-9:q['class']='perennial_spilling' if outf>1e-6 else 'perennial_closed'
  else:q['class']='seasonal'
  cls[q['class']]+=1
  if q['class'].startswith('perennial'):
   meanlev=float(np.interp(np.mean(S),vol,lev));wa=float(np.interp(meanlev,np.asarray(sc['level_m']),np.asarray(sc['wet_area_m2'])));q['mean_wet_area_m2']=wa;wet_area+=wa;wet_vol+=float(np.mean(S))
  results.append(q)
 # Pools on the authored receiving course.
 bank=np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz')
 nyx=np.rint(bank['target_local_yx']).astype(int)
 nyx[:,0]=np.clip(nyx[:,0],0,z.shape[0]-1);nyx[:,1]=np.clip(nyx[:,1],0,z.shape[1]-1)
 on_course=sorted(set(int(v) for v in labels[nyx[:,0],nyx[:,1]] if v>0))
 course_cls={str(l):next(q['class'] for q in results if q['label']==l) for l in on_course}
 deep=sorted((q for q in results if 'minimum_storage_m3' in q),key=lambda q:-q['maximum_storage_m3'])[:8]
 report=dict(status='WINDOW_WATER_INTERPRETATION_FORCING_BOUND_NOT_ACCEPTANCE',fit_sha256=fr['payload_sha256'],transient_kernel_sha256=sha(R.__file__),climate=[dict(name=m['name'],version=m['version'],sha256=m['sha256']) for m in (a2m,prm)],forcing_combos=int(uk.size),components=int(ncomp),classes=cls,stray_pit_cells_outside_components=stray,edge_routed_annual_m3=lost,perennial_mean_wet_area_m2=wet_area,perennial_mean_storage_m3=wet_vol,course_pool_labels=course_cls,deepest_solved=deep,actual_catchment_forcing_bound=True,actual_terrain_routed_window_only=True,terrain_attempts=0,layouts=0,
  limitations=['Window-local interpretation; inflow from outside the window and onward receiving destinations are not represented.','The stage-storage tables stop 2 m above each spill; higher transient heads would refuse, none is expected at these inflows.','Outlet width equals sill-contact length and the legacy 1.7 weir coefficient; site/class calibration remains open.','Hierarchy-unqualified components (multi-part stages) and pool merging across spills are reported, not solved.','This is interpretation evidence for flat-reach/water disposition, not pond, lake or drainage acceptance, which stay with the author and the scientific gates.'])
 save('WATER_INTERPRETATION.json',dict(status=report['status'],results=results))
 save('READBACK.json',report)
 print(json.dumps({k:report[k] for k in ('status','classes','stray_pit_cells_outside_components','edge_routed_annual_m3','perennial_mean_wet_area_m2','course_pool_labels')}),flush=True)
