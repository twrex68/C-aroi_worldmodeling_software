"""Opt-in redistribution of existing incision shares on eligible plain districts.
REUSE CHECK: F15 already has three dissection scales, physical routing, caps,
mean conservation and immutable source support. Change only depth allocation.
"""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'l3_plains_stage_v15.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='13d83948d737f0c075eb41e67ff353afc01e04034fe2266e1b5e219208e9cff5'
 parent=p.read_text(encoding='utf8');body=parent;edits=[]
 def change(old,new):
  nonlocal body
  assert body.count(old)==1,old;body=body.replace(old,new,1);edits.append((old,new))
 change('    ap.add_argument("--no-plate", action="store_true")','''    ap.add_argument("--no-plate", action="store_true")
    ap.add_argument('--plain-scale-shares',default=None,help='JSON district codes and coarse/mid/fine shares; total existing allocation conserved')''')
 change('    land_floor = ~(cls == CLS["rift"])','''    detail_mask=None;detail_spec=None
    if a.plain_scale_shares:
        detail_spec=json.loads(a.plain_scale_shares)
        assert set(detail_spec)=={'districts','shares'}
        assert detail_spec['districts'] and all(isinstance(c,int) and 1<=c<=16 for c in detail_spec['districts'])
        shares=detail_spec['shares'];assert len(shares)==len(SCALES) and all(np.isfinite(v) and v>=0 for v in shares)
        assert abs(sum(shares)-sum(r[2] for r in SCALES))<1e-12
        detail_mask=(cls==CLS['plain'])&np.isin(dist_px,detail_spec['districts'])&~protF&~water
        detail_mask &= ~_oddity_disc_mask_v9(slug,H,W,dy,dx)
        snapshot('detail_eligible',detail_mask)
    land_floor = ~(cls == CLS["rift"])''')
 change('    rep = dict(amplitude_a=A_AMP, plains_B=PLAINS_B)','''    rep = dict(amplitude_a=A_AMP, plains_B=PLAINS_B)
    if detail_spec:rep['plain_scale_shares']=dict(config=detail_spec,eligible_cells=int(detail_mask.sum()),baseline_shares=[r[2] for r in SCALES],total_allocation_unchanged=True)''')
 old='''        z, chan, cmax = dissect(z, z1, acc, recv, fields["depth"], fields["width"], fields["floor_frac"], acc0, dshare, wshare,
                                protF, land_floor, A_AMP, band_mult=eb_mult)'''
 new='''        effective_share=dshare
        if detail_mask is not None:
            effective_share=np.where(detail_mask,detail_spec['shares'][[r[0] for r in SCALES].index(sname)],dshare).astype(np.float32)
        z, chan, cmax = dissect(z, z1, acc, recv, fields["depth"], fields["width"], fields["floor_frac"], acc0, effective_share, wshare,
                                protF, land_floor, A_AMP, band_mult=eb_mult)
        del effective_share'''
 change(old,new)
 restored=body
 for old,new in reversed(edits):restored=restored.replace(new,old,1)
 assert restored==parent
 before={n.name:ast.dump(n) for n in ast.parse(parent).body if isinstance(n,ast.FunctionDef)}
 after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
 assert all(before[k]==after[k] for k in before if k!='main')
 out=here/'l3_plains_stage_v16.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
 print('Null path reconstructs parent; all scientific kernels AST exact; one allocation lever')
if __name__=='__main__':main()
