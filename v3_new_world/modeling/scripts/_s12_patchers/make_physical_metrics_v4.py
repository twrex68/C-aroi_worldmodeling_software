"""Extend existing F5 diagnostics with explicit, checked spatial support.

REUSE CHECK: F5 v3 physical_diagnostics owns these measurements; anchors v8
owns saved GIS views, source inspector v6 owns visual context. Retain all F5
kernels and default arithmetic. This patch adds no terrain or acceptance gate.
"""
import ast
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parent = root / 'cearoi_f5_metrics_v3.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest() == '78965e781152b7cd3145ce1b61fbc04ad1e01b5b5ced9eb518fe62a31d5aef10'
old = parent.read_text(encoding='utf-8')
new = old.replace('def physical_diagnostics(z, spacing_km, collar_km=15.0):',
                  'def physical_diagnostics(z, spacing_km, collar_km=15.0, *, bands_km=None):', 1)
needle = '    gy, gx = np.gradient(z, dy*1000, dx*1000)'
addition = '''    # ALL terrain subclasses need 6-12 qualified Earth examples before/after
    # shaping. A cropped metric must not claim exterior support it does not own.
    # Gaussian radius follows scipy's default truncate=4, rounded to nearest
    # integer; curvature adds two gradient stencils. The 10 km extremum window
    # uses the same odd sample count as the retained v3 calculation below.
    bands = ((1, 3), (3, 6), (6, 15)) if bands_km is None else tuple(bands_km)
    if (not bands or not np.isfinite(collar_km) or collar_km < 0
            or any(len(b) != 2 or not np.isfinite(b).all()
                   or b[0] <= 0 or b[1] <= b[0] for b in bands)):
        raise ValueError('invalid physical bands/collar')
    radii = []
    for step in (dy, dx):
        band_radius = max(int(hi/step + .5) for lo, hi in bands
                          if lo >= 2.4 * max(dy, dx)) if any(
                              lo >= 2.4 * max(dy, dx) for lo, hi in bands) else 0
        curve_radius = int(4.0/step + .5) + 2
        relief_radius = (max(3, round(10/step)) | 1) // 2
        radii.append(max(band_radius, curve_radius, relief_radius))
    cy_idx, cx_idx = np.nonzero(core)
    if (cy_idx.min() < radii[0] or cy_idx.max() + radii[0] >= h
            or cx_idx.min() < radii[1] or cx_idx.max() + radii[1] >= w):
        raise ValueError('measurement kernel reaches unknown exterior support')
    selected_bands = bands
'''
assert old.count(needle) == 1
new = new.replace(needle, addition + needle, 1)
assert new.count('for lo, hi in ((1, 3), (3, 6), (6, 15)):') == 1
new = new.replace('for lo, hi in ((1, 3), (3, 6), (6, 15)):', 'for lo, hi in selected_bands:', 1)
new = '# REUSE CHECK: F5 v3; complete filter support, no new kernels. See make_physical_metrics_v4.py.\n' + new
def functions(text):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(text).body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
a, b = functions(old), functions(new)
assert a.keys() == b.keys()
assert all(a[k] == b[k] for k in a if k != 'physical_diagnostics')
target = root / 'cearoi_f5_metrics_v4.py'
with target.open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(new)
print(hashlib.sha256(target.read_bytes()).hexdigest())
