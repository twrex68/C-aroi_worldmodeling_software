"""Bounded R151 source-apex trial, reusing the installed cone and fill functions.
REUSE CHECK: lp_cone/lp_fill already own shape and drainage repair. The only
experimental function change selects the source apex; no parallel cone formula.
This is a complete padded lone-70 preview, not a producer or accepted terrain.
"""
import ast, hashlib, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_mountain_lem_v62 as D
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4]; rf=root/'v3_new_world/modeling/intermediates/rf1'; old=rf/'mountain_lem_20261027_candidatefirst_full_v61_lp'
evidence=root/'ChatGPT/world_model/evidence/LP_R04_20261025'; output=evidence/'source_core_preview_20261028.npz'; receipt=output.with_suffix('.json')
assert not output.exists() and not receipt.exists()
full=np.load(old/'lp_lem.npy',mmap_mode='r'); box=(1006,3879,1251,4147); y0,x0,y1,x1=box; ss=(slice(y0,y1),slice(x0,x1)); z=full[ss].astype(float)
with np.load(root/'Review/overlays and ai output/LP_R151_postfit_previews_20261028/bounded_previews.npz') as a:
    b=a['l70_box'].astype(int); z[b[0]-y0:b[2]-y0,b[1]-x0:b[3]-x0]=a['l70_after']
with np.load(rf/'partition_20260924_v17d_lp/lp_partition.npz') as a: cls=a['cls'][ss]
with np.load(rf/'uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz') as a:
    src=a['source_reference_m'][ss]; ceil=a['ceiling'][ss].astype(float); target=a['lone_target'][ss]
dom=np.load(old/'lp_lem_domain.npy',mmap_mode='r')[ss]; lab,n=nd.label(cls==5,np.ones((3,3),bool)); i=int(lab[1127-y0,4027-x0]); sl=nd.find_objects(lab)[i-1]; m=lab==i
geo=SG.sheet_geom('lp',*full.shape); dy,dx=geo.step_at(1127,4027); step=float(np.mean(geo.mean_step_km())); rpx=max(2,round(D.LONE_RING_KM/step))
cy,cx=np.unravel_index(np.argmax(np.where(m,src,-np.inf)),m.shape); top=float(target[cy,cx]); before=z.copy(); assert not np.isin(cls,(7,9)).any()
ns=dict(vars(D),zz=z,ceil=ceil,dom=dom,z_rec=src,cls=cls,lab_l=lab,lone_any_=cls==5,lp_done=np.zeros(z.shape,bool),lp_top_fix=[],lp_rpx=rpx,ps_rel=None,H=z.shape[0],W=z.shape[1],y0w=y0,x0w=x0)
producer=Path(D.__file__).read_bytes(); assert hashlib.sha256(producer).hexdigest()=='05aee67b69f48b16c8669918b7bf3d24c2ca6c87be1b549aa8d40f1fe6b485a2'
tree=ast.parse(producer.decode('utf-8')); defs=[v for v in ast.walk(tree) if isinstance(v,ast.FunctionDef) and v.name in ('lp_cone_win','lp_fill','lp_cone')]
cone=next(v for v in defs if v.name=='lp_cone'); idx=next(j for j,v in enumerate(cone.body) if isinstance(v,ast.If) and ast.unparse(v.test).startswith('top_c > cur_top'))
cone.body[idx:idx+1]=ast.parse('cy_, cx_ = np.unravel_index(np.argmax(np.where(mm_, z_rec[s3_], -np.inf)), mm_.shape)\napex_ = "source_core"').body
exec(compile(ast.fix_missing_locations(ast.Module(body=defs,type_ignores=[])),'<bounded-source-apex-probe>','exec'),ns)
checks=lambda a:D.lone_checks(a,src,cls,lab,i,sl,rpx,dy,dx,dom=dom)
ck=checks(z); rc=ck['r_eq_km']+max(D.LONE_SKIRT_CELLS*.5*(dy+dx),D.LONE_SKIRT_FRAC*ck['r_eq_km']); support=ns['lp_cone_win'](sl,rc,dy,dx)
assert all(v.start>0 and v.stop<n for v,n in zip(support,z.shape)), 'Incomplete cone/ring support'
action=ns['lp_cone'](i,sl,ck,top,True,dy,dx,'R151 source-core proposal'); after=checks(z)
assert after['prom_ok'] and after['shape_ok_dom'] and np.isfinite(z).all() and np.array_equal(z[~dom],before[~dom])
np.savez_compressed(output,l70_before=full[ss],l70_after=z.astype('float32'),l70_source=src,l70_box=np.array(box))
record=dict(status='BOUNDED_SOURCE_APEX_PREVIEW_NOT_ADOPTED',source_driver_sha256=hashlib.sha256(producer).hexdigest(),box=box,complete_support=True,before=ck,after=after,action=action,
            changed_cells=int(np.count_nonzero(z!=before)),outside_lone_changed=int(np.count_nonzero((z!=before)&~m)),held_changed=0,output_sha256=hashlib.sha256(output.read_bytes()).hexdigest())
receipt.write_text(json.dumps(record,indent=2),encoding='utf-8'); print(json.dumps(record))
