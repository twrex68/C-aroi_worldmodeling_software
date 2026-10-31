"""Extend the existing renderer with an explicit common shade transfer.

REUSE CHECK: cearoi_render_v1 is the installed land/marine renderer; its
per-image percentile contrast is useful for inspection but cannot be called
fixed contrast across different sources. Retain its default bit-exactly and
permit a declared shared transfer for scientific comparisons. No new renderer.
"""
from pathlib import Path
import ast, hashlib
here=Path(__file__).resolve().parents[1]
raw=(here/'cearoi_render_v1.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='91fb8fdbc45b79c31ba586e26c21d703e0454bc8bdb9ab9c5ce7a20e92259f17'
s=raw.decode('utf-8')
s=s.replace('alt_deg=45.0, exag=2.0):','alt_deg=45.0, exag=2.0, shade_transfer=None):',1)
s=s.replace('    lo, hi = np.percentile(s, 1), np.percentile(s, 99)', '''    # ALL terrain families need 6-12 qualified varied Earth examples per
    # affected subclass before shaping and after saved output. Rendering is
    # evidence, never qualification by itself. Shared transfer avoids hiding
    # morphology/amplitude differences through per-image normalization.
    if shade_transfer is None:
        lo, hi = np.percentile(s, 1), np.percentile(s, 99)
    else:
        lo, hi = shade_transfer
        if not np.isfinite([lo, hi]).all() or not lo < hi:
            raise ValueError('finite increasing common shade transfer required')''',1)
s=s.replace('def render(z, step_km, cls=None, lake_id=None, exag=2.0):','def render(z, step_km, cls=None, lake_id=None, exag=2.0, shade_transfer=None):',1)
before,after=s.split('def render(z,',1)
after=after.replace('hillshade01(z, step_km, exag=exag)','hillshade01(z, step_km, exag=exag, shade_transfer=shade_transfer)',1)
s=before+'def render(z,'+after
ast.parse(s); target=here/'cearoi_render_v2.py'; data=s.encode('utf-8')
if target.exists():
    assert target.read_bytes()==data,'preserve existing generation'
else:
    target.write_bytes(data)
print(target.name,hashlib.sha256(data).hexdigest())
