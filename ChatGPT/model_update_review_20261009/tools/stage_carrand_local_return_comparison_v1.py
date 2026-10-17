"""Create a comparison that changes only infeasible native shore constraints."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'compare_carrand_growth_returns_v1.py').read_text(encoding='utf-8')
replacements=[
 ('compare_carrand_growth_returns_v1','compare_carrand_local_returns_v1'),
 ("module='compare_carrand_local_returns_v1';stem='carrand_growth_return_comparison_v1'","module='compare_carrand_local_returns_v1';stem='carrand_local_return_comparison_v1'"),
 ("floor=np.full(z.shape,-np.inf,np.float64);constraints=[]","floor=np.full(z.shape,-np.inf,np.float64);constraints=[]\n        repair=absolute[yy,xx]<target;ry=yy[repair];rx=xx[repair]"),
 ("slack=float(native[y,x])-float(t);allowance=max(0.,slack-.01)/mass","is_repair=bool(absolute[y,x]<t)\n            slack=float(native[y,x] if is_repair else absolute[y,x])-float(t);allowance=max(0.,slack-.01)/mass"),
 ("constraints.append((y,x,ids,ww))","constraints.append((y,x,ids,ww,is_repair))"),
 ("zero_increment_identity=np.array_equal((base+back(np.zeros(z.shape,np.float64))).astype(np.float32),native)","repair_cells_start_exact=np.array_equal((base+back(np.zeros(z.shape,np.float64))).astype(np.float32)[ry,rx],native[ry,rx]),repair_only_failed_floor_controls=bool((absolute[ry,rx]<floors[ry,rx]).all())"),
 ("result=np.where(nown,base+back(delta),base).astype(np.float32)","original=back(end.astype(np.float64)).astype(np.float32)\n            result=np.where(nown,original,native)\n            repaired=(base+back(delta)).astype(np.float32)\n            result[ry,rx]=repaired[ry,rx]\n            outside=nown.copy();outside[ry,rx]=False\n            checks[case+'_original_return_elsewhere']=np.array_equal(result[outside],original[outside])"),
 ("errors=[abs(float(np.float32(float(native[y,x])+float(ww@delta[ids,x])))-float(result[y,x])) for y,x,ids,ww in constraints]","errors=[abs(float(np.float32(float(native[y,x])+float(ww@delta[ids,x]) if repaired else float(ww@end[ids,x])))-float(result[y,x])) for y,x,ids,ww,repaired in constraints]"),
 ("model_floor_m=floor[fi])","model_floor_m=floor[fi],repair_native_y=ry,repair_native_x=rx,repair_native_start_m=native[ry,rx],repair_absolute_zero_step_m=absolute[ry,rx])"),
 ("model_floor_cells=int(fi.sum()),absolute_return_floor_violations","model_floor_cells=int(fi.sum()),repaired_native_cells=len(ry),maximum_repair_zero_step_delta_m=float((native[ry,rx]-absolute[ry,rx]).max()) if len(ry) else 0.,absolute_return_floor_violations"),
 ("CARRAND_GROWTH_RETURN_COMPARISON_v1.json","CARRAND_LOCAL_RETURN_COMPARISON_v1.json"),
 ("scope='All52 actual native source contexts compared,51 rows-up and one unchanged native. Candidate increment return tested against sparse independent weights with representable conservative bounds. No actual erosion, production adoption, volume conservation or author terrain approval claimed. Absolute zero-step bias arrays retained to evaluate scope before selecting integration.'","scope='Localized candidate only: original return remains bit-exact at every owned native cell except preidentified zero-step floor violations. Those cells transfer increments onto their unchanged native start. All326 constraints have representable conservative pre-erosion bounds; no post-erosion clamp. All52 contexts compared. No production adoption, completed erosion, volume-conservation or terrain approval claimed.'")]
for old,new in replacements:
    assert old in s,old;s=s.replace(old,new)
compile(s,'local_return_comparison','exec')
with (ROOT/T/'compare_carrand_local_returns_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Created localized comparison; retains existing comparison hold.')
