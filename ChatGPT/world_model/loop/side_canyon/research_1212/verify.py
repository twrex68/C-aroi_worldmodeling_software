"""Run from a fresh evaluation directory. Compare to the frozen expected JSON."""
import numpy as np, hashlib, json
from pathlib import Path
root=Path(__file__).resolve().parent
def digest(b): return hashlib.sha256(b).hexdigest()
def read(f):return json.loads((root/'expected'/f).read_text(encoding='utf-8-sig'))
out={}
for file,expected in read('inputs.json').items():
    assert digest((root/file).read_bytes())==expected,file
for mode in ('published','repeat','no_smoothing','single_scale','constant_area','uniform'):
    with np.load(root/(mode+'.npz')) as f:
        arrays={k:f[k] for k in ('height','drain','receivers')}
    assert {k:digest(a.tobytes()) for k,a in arrays.items()}==read(mode+'.json')['hashes'],mode
    z=arrays['height']
    r=arrays['receivers'].ravel()
    assert np.all((0<=r)&(r<z.size))
    i=np.arange(r.size)
    assert (abs(r//256-i//256)<=1).all() and (abs(r%256-i%256)<=1).all()
    dest=r.copy()
    for _ in range(16): dest=dest[dest]
    assert (dest==128).all() and r[128]==128
    if mode=='published': ref=z.copy(); tree=r.copy()
    edge=(r!=i)
    diff=(z.ravel()[r]-z.ravel())[edge]
    assert (diff<=0).all()
    out[mode]=dict(level_edges=int((diff==0).sum()),outlet_area_km2=float(arrays['drain'].ravel()[128]/1e6),
        rms_m=float(np.mean((z-ref)**2)**.5),changed_receivers=int((r!=tree).sum()),
        center_range_m=float(np.ptp(z[28:-28,28:-28])))
    if mode in ('constant_area','uniform'):
        expected=[[d,50e6 if mode=='constant_area' else d*d] for d in [400,200,100,50] for _ in range(6)]
        assert json.loads((root/(mode+'-source.json')).read_text())==expected
print(json.dumps(out,indent=2))
(root/'verification.json').write_text(json.dumps(out,indent=2))
