"""Approved partial-footprint support repair, optional and default exact.
REUSE CHECK: S21.prepare_fine_support / transfer guards; diagnosed footprint
gaps at diagonal native joins. All touched native class/district, water and
protection obligations remain conservative. No terrain, source or datum change.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];raw=(p/'l3_source_support_v21.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='4481ff6dab33124439878312c48e0e951c77914c7b2be7fd854c3cf9eb96fe39'
s=raw.decode();t=s.replace('expected_district, chunk_rows=96):','expected_district, chunk_rows=96, *, basin_ownership="contained"):')
start=t.index('def prepare_fine_support(');end=t.index('\n\n\n\n_TRANSFER_KERNELS',start);b=t[start:end]
b=b.replace("    height=np.asarray(native['height']);ph,pw=height.shape",'''    if basin_ownership not in ('contained','touch'):
        raise ValueError('Unknown fine basin ownership')
    # ALL terrain families need 6-12 qualified fine GIS/image references.
    # Touch-mode repairs only sampling ownership; caller must bind explicit
    # authorized extra cells and verify source continuity and terminal guards.
    height=np.asarray(native['height']);ph,pw=height.shape''')
b=b.replace("eligible&=(native['basin'][yy,xx] & ~native['held'][yy,xx]", "eligible&=((native['basin'][yy,xx] if basin_ownership=='contained' else True) & ~native['held'][yy,xx]")
b=b.replace('        # Outside samples are never used;', "        if basin_ownership=='touch':eligible&=touch\n        # Outside samples are never used;")
b=b.replace('    return result,report', '''    if basin_ownership=='touch':
        report.update(basin_ownership='touch',limitation='Only native basin containment relaxed; all intersected class/district/water/protection checks retained. Caller scope and fine topology still required.')
    return result,report''')
t=t[:start]+b+t[end:]
f=lambda v:{n.name:ast.dump(n) for n in ast.parse(v).body if isinstance(n,ast.FunctionDef)}
a,c=f(s),f(t);assert {k for k in a if a[k]!=c[k]}=={'prepare_fine_support'}
dest=p/'l3_source_support_v22.py';assert not dest.exists();dest.write_text(t,encoding='utf-8',newline='\n')
print('S22 optional touched basin support; all other functions exact')
