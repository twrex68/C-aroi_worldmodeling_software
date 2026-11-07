"""Leave a numerical rounding margin beneath the unchanged 25 m ceiling.
Reuse source25 anchor/footprint arithmetic. NativeTransform composes scaled
world coordinates; subtracting these nearly equal values incurs roundoff in
its numerical Jacobian. The physical certificate itself remains unchanged.
"""
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_source_support_v25.py').read_text(encoding='utf-8')
a="    dy=frame['dlat_deg']"
b="    # 1 ppm below the requested maximum: numerical margin, not a coarser grid.\n    sampling_step=max_step_km*(1.-1e-6)\n    dy=float(sampling_step/M.KM_PER_DEG)"
assert s.count(a)==1;s=s.replace(a,b)
a='dx=float(max_step_km/(M.KM_PER_DEG*np.cos(np.radians(closest))))'
assert s.count(a)==1;s=s.replace(a,'dx=float(sampling_step/(M.KM_PER_DEG*np.cos(np.radians(closest))))')
s=s.replace('frame.update(H=h,W=w,lat_n=top,lon_w=left,dlon_deg=dx,','frame.update(H=h,W=w,lat_n=top,lon_w=left,dlat_deg=dy,dlon_deg=dx,')
target=p/'l3_source_support_v26.py';assert not target.exists();target.write_text(s,encoding='utf-8');print(target)
