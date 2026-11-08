"""Native confluence census; no new terrain, imposed route or editable mask.
REUSE CHECK: saved native inventory, route3 order, geometry3/source23 plan.
Numerical neighbors identify omitted context; they do not prove whole banks.
"""
from pathlib import Path
import os,json,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_receiving_interfaces_20261103';work=ev/'_w_priface_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v23 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
@njit(cache=False)
def census(order,r,area,protect,other,w):
 n=len(r);count=np.ones(n,np.int64);a=area.copy();p=protect.astype(np.int64);o=other.astype(np.int64)
 ymin=np.arange(n)//w;ymax=ymin.copy();xmin=np.arange(n)%w;xmax=xmin.copy();donors=np.zeros(n,np.int32)
 for i in order:
  j=r[i]
  if j>=0:
   count[j]+=count[i];a[j]+=a[i];p[j]+=p[i];o[j]+=o[i];donors[j]+=1
   ymin[j]=min(ymin[j],ymin[i]);ymax[j]=max(ymax[j],ymax[i]);xmin[j]=min(xmin[j],xmin[i]);xmax[j]=max(xmax[j],xmax[i])
 return count,a,p,o,ymin,ymax,xmin,xmax,donors
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 src=ev/'production_geography_review_20261103';report=read(src/'READBACK.json');assert sha(src/'native_inventory.npz')==report['inventory_sha256']
 with np.load(src/'native_inventory.npz') as d:data={k:d[k] for k in ('height_m','origin_yx','receivers','protect','instance','pilot_native_support','first_shared_receiving_catchment','parent_tributary')}
 z=data['height_m'];h,w=z.shape;oy,ox=data['origin_yx'];r=data['receivers'].ravel();g=G.sheet_geom('lp');metric=g.geom_grid(np.arange(oy,oy+h),np.arange(ox,ox+w));order,ok=njit(cache=False)(R.kahn_order.py_func)(r,np.ones(z.size,bool));assert ok
 count,area,protected,other,ymin,ymax,xmin,xmax,donors=census(order,r,metric['area_km2'].ravel(),data['protect'].ravel(),(data['instance'].ravel()!=24),w)
 cut=report['edge_contacts']['first_shared_native_yx'];node=(cut[0]-oy)*w+cut[1]-ox;rows=[];previous=0.;path=[]
 while node>=0:
  path.append(int(node));yy,xx=divmod(node,w);box=[int(ymin[node]+oy),int(ymax[node]+oy+1),int(xmin[node]+ox),int(xmax[node]+ox+1)]
  frame=S.plan_fine_frame(g,box,.025,4_000_000_000);cells=frame['H']*frame['W'];q=r[node]
  rows.append(dict(native_yx=[int(yy+oy),int(xx+ox)],height_m=float(z.ravel()[node]),upstream_cells=int(count[node]),area_km2=float(area[node]),new_area_since_previous_km2=float(area[node]-previous),
   direct_donors=int(donors[node]),bbox_yxyx=box,rectangle_cells=cells,within_64m_rectangle_budget=bool(cells<=64000000),protected_upstream_cells=int(protected[node]),outside_instance24_cells=int(other[node]),
   terminal=bool(q<0),complete_fine_banks=False))
  previous=area[node];node=int(q)
 assert len(path)==len(set(path))
 parent=read(ev/'tributary_inventory_20261031_v3/TRIBUTARY.json')['cut_yx'];at_parent=next(i for i,row in enumerate(rows) if row['native_yx']==parent)
 confluences=[row for row in rows[at_parent+1:] if row['direct_donors']>1]
 first_over=next((row for row in rows if not row['within_64m_rectangle_budget']),None)
 eligible=[row for row in confluences if row['within_64m_rectangle_budget']]
 # Inspect physical cardinal steps of an unchanged-lattice extension, without adopting it.
 ar=read(ev/'holistic_alignment_20261102/READBACK.json');fg=G.sheet_geom('lp',frame=ar['frame']);registration=[]
 for label,row in [('shared',rows[0]),('parent',rows[at_parent])]+([('first_downstream_confluence',confluences[0])] if confluences else []):
  box=row['bbox_yxyx'];ny=np.array([box[0]-.5,box[1]-.5]);nx=np.array([box[2]-.5,box[3]-.5]);lat,lon=g.latlon(ny[:,None],nx[None,:]);fy,fx=fg.inverse(lat,lon)
  bounds=[int(np.floor(fy.min())),int(np.ceil(fy.max())),int(np.floor(fx.min())),int(np.ceil(fx.max()))];test=fg.geom_grid(np.array([bounds[0],bounds[1]]),np.array([bounds[2],bounds[3]]))
  registration.append(dict(id=label,original_lattice_bounds=bounds,original_lattice_cells=(bounds[1]-bounds[0])*(bounds[3]-bounds[2]),
   maximum_cardinal_step_m=float(1000*max(np.hypot(test['gyy'],test['gyx']).max(),np.hypot(test['gxy'],test['gxx']).max())),adopted=False))
 summary=dict(status='NATIVE_INTERFACE_CHOICES_NOT_FINE_BANK_APPROVAL',all_receivers=rows,parent_index=at_parent,first_confluences_after_parent=confluences[:6],first_budget_exceedance=first_over,
  confluences_within_64m=len(eligible),original_lattice_extension=registration,source_sha256=sha(src/'native_inventory.npz'),terrain_attempts=0,layouts=0,
  limitations=['Neither raw confluence nor within-budget rectangle is a qualified bank-complete fine boundary.','Do not choose a cut merely because it fits the cap, impose coarse receiver geometry, or generate all upstream basins to obtain interpolation support.','Accepted terrain and its outlet have not changed.'])
 with (out/'READBACK.json').open('x') as f:json.dump(summary,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps({k:v for k,v in summary.items() if k!='all_receivers'}),flush=True)
