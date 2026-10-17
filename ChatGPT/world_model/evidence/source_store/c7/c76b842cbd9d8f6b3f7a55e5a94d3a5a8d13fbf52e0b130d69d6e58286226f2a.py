"""Stage candidate fine inputs with explicit localized return controls."""
from prepare_carrand_region143_context_v3 import ROOT,T,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_return_comparison_v1';held(TAG)
s=(ROOT/T/'build_carrand_fit_region_fine_start_v4.py').read_text(encoding='utf-8')
changes=[
 ("margin=back[fy_idx,fx_idx]-target;del back","original_margin=back[fy_idx,fx_idx]-target\n    repair=original_margin<0\n    margin=original_margin.copy();margin[repair]=zs_t[fy_idx[repair],fx_idx[repair]].astype(np.float64)-target[repair]\n    del back"),
 ("allowed=(margin[n]-reserve)/mass","allowed=max(0.,margin[n]-reserve)/mass"),
 ("    worst=[];formula_error=[]","    finite=np.isfinite(floor);rounded=floor[finite].astype(np.float32);low=rounded.astype(np.float64)<floor[finite]\n    rounded[low]=np.nextafter(rounded[low],np.float32(np.inf));floor[finite]=rounded.astype(np.float64)\n    worst=[];formula_error=[]"),
 ("worst.append(float(np.sum(w*values))-target[n])","worst.append(float(zs_t[y,x])+float(np.sum(w*(values-z[rows,x]))) -target[n] if repair[n] else float(np.sum(w*values))-target[n])"),
 ("-(margin[n]+target[n])","-(original_margin[n]+target[n])"),
 ("original_return_satisfies_all_native_floors=not len(margin) or bool(np.min(margin)>=.01)","localized_reference_satisfies_all_native_floors=not len(margin) or bool(np.min(margin)>=0)"),
 ("np.min(worst)>=.009999","np.min(worst)>=-1e-9"),
 ("native_bbox=np.array(box),model_shape","repair_native_y=fy_idx[repair],repair_native_x=fx_idx[repair],repair_native_start_m=zs_t[fy_idx[repair],fx_idx[repair]],original_native_floor_margin_m=original_margin,\n        native_bbox=np.array(box),model_shape"),
 ("initial_native_floor_margin_min_m=float(np.min(margin)) if len(margin) else None,","initial_native_floor_margin_min_m=float(np.min(original_margin)) if len(original_margin) else None,\n        localized_reference_margin_min_m=float(np.min(margin)) if len(margin) else None,localized_return_repair_cells=int(repair.sum()),localized_return_required=bool(repair.any()),production_admitted=False,"),
 ("CARRAND_FIT_REGION_FINE_START_v4","CARRAND_FIT_REGION_FINE_START_v5"),
 ("Original actual-region fine start and registered geometry evaluated. Conservative per-model-cell removal bounds derived from positive return weights, held contributions and existing native-floor slack; no height is raised or patched. Saved sparse bounds must be enforced inside erosion. Parameter resampling and independent verification remain.","Original model start, ownership, outlets and geometry unchanged. Localized return controls rebase only infeasible zero-step native shore constraints onto their native start; other native cells use original return. Positive-weight floor bounds round upward to float32 and are enforced before erosion. Candidate inputs only; dedicated return/rounding verification and all parameter checks required before production.")]
for old,new in changes:assert old in s,old;s=s.replace(old,new)
compile(s,'local_start','exec')
with (ROOT/T/'build_carrand_fit_region_fine_start_v5.py').open('xb') as f:f.write(s.encode('utf-8'))
cfg=read(P+'carrand_growth_rows_fine_start_v1.json');cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
r,rr=passed('carrand_local_return_comparison_v1');cfg['inputs']['localized_return_comparison']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='localized_return_comparison',receipt=rr,control=r['result']['control']))
cfg.update(region_worker_module='build_carrand_fit_region_fine_start_v5',region_worker=ref(T+'build_carrand_fit_region_fine_start_v5.py'))
deps=read(cfg['inputs']['provenance_dependencies']['path'])
for name in ('build_carrand_fit_region_fine_start_v5','stage_carrand_local_fine_start_v1'):deps['sources'].append(ref(T+name+'.py'))
stem='carrand_growth_rows_local_start_v1';save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg)
print(E+stem+'.json')
