"""Adapt the retained independent component verifier to separate stage paths."""
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[3]
s=(R/'ChatGPT/world_model/evidence/fi13/verify_component.py').read_text(encoding='utf-8')
s=s.replace('v142','v143')
start=s.index("r=stages['witness_receiver']")
end=s.index('assert np.array_equal(final',start)
s=s[:start]+'''witness_counts={}
for name,origin,prefix in (('initial',base,'initial_'),('final',stages['initial_m'],'')):
    z=fields[name];r=stages[prefix+'witness_receiver'].ravel();d=stages[prefix+'witness_drop_m'].ravel();edges=r>=0
    assert np.all(z.ravel()[edges].astype(float)-z.ravel()[r[edges]]>=d[edges])
    ids=np.flatnonzero(edges);row,col=np.divmod(ids,W);rr,cc=np.divmod(r[ids],W)
    dx=radius*np.cos(np.radians(f['lat_n']-(row+.5)*f['dlat_deg']))*math.radians(f['dlon_deg'])
    length=np.hypot((rr-row)*49.,(cc-col)*dx)
    fall=origin.ravel()[ids].astype(float)-origin.ravel()[r[ids]]
    expected=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
    np.testing.assert_allclose(d[ids],expected,rtol=1e-7,atol=0)
    witness_counts[name]=dict(edges=int(edges.sum()),uphill_in_origin=int(np.sum(fall<=0)))
# Independent all-cell nearest fixed-centre great-circle distances and taper.
lat=np.radians(f['lat_n']-(y.ravel()+.5)*f['dlat_deg'])
lon=np.radians(f['lon_w']+(x.ravel()+.5)*f['dlon_deg'])
fy,fx=lat[fixed.ravel()],lon[fixed.ravel()]
distance=np.empty(base.size)
for first in range(0,base.size,256):
    la,ln=lat[first:first+256,None],lon[first:first+256,None]
    hav=np.sin((la-fy)/2)**2+np.cos(la)*np.cos(fy)*np.sin((ln-fx)/2)**2
    distance[first:first+256]=2*radius*np.arcsin(np.sqrt(np.clip(hav,0,1))).min(axis=1)
t=np.clip(distance.reshape(base.shape)/250.,0,1);t=t*t*(3-2*t)
assert np.all(abs(stages['initial_m'].astype(float)-base)<=10*t+1e-7)
assert np.all(stages['initial_m'].astype(float)-final<=4*t+1e-7)
''' +s[end:]
s=s.replace("witness_edges=int(edges.sum()),grade_formula_independently_checked=True,","witness_checks=witness_counts,grade_formula_independently_checked=True,local_taper_budgets_independently_checked=True,")
dest=D/'verify_component.py';assert not dest.exists();dest.write_text(s,encoding='utf-8')
