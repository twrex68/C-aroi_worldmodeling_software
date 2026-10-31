"""Preserve accepted carved mountain terrain during the later interior-floor pass.
REUSE CHECK: interiors v12 already has an exemption domain and a physical
no-wall taper; Stage F already holds the verified Stage D domain. The author's
current instruction keeps accepted carving/outlet and raises beds before erosion.
Reuse those masks/taper instead of re-lifting carved mountains or restoring them
after a lift. No new height, width, noise, basin or outlet formulation.
Default flag off recovers the exact parent. Drawn pass class 8 keeps its separate
authorized pass treatment; native held controls and saved pass routes still win.
"""
import ast,hashlib,os
from pathlib import Path

def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_mountain_interiors_v12.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='1b441f07b38780ba739e32bccd01a18b6c0ed0160ef0f13c46c08518a7a0c4bd'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    a = ap.parse_args()', '''    ap.add_argument("--preserve-carved-domain",action="store_true",
                    help="Keep the verified carved mountain domain out of later floor uplift")
    a = ap.parse_args()
    if a.preserve_carved_domain and not a.native_source:
        raise ValueError("Carved-domain preservation requires native source and verified metadata")''')
    change('        exempt |= native["held"]', '''        exempt |= native["held"]
        if a.preserve_carved_domain:
            carved = crop(np.load(Path(a.lem)/f"{a.slug}_lem_domain.npy",mmap_mode="r")) & (cls != 8)
            # Use the existing exemption and its existing no-wall taper BEFORE
            # computing the floor; never restore low cells behind a raised rim.
            exempt |= carved
            no_wall |= carved''')
    change('        report["native_fixed_lakes"] = sorted(a._native_fixed_lakes)', '''        report["native_fixed_lakes"] = sorted(a._native_fixed_lakes)
        if a.preserve_carved_domain:
            report["carved_domain"] = dict(cells=int(carved.sum()),pass_class_excluded=8,
                unchanged=bool(np.array_equal(Z[carved],Z_in[carved])),
                boundary_rule="existing no-wall taper before floor application")
            if not report["carved_domain"]["unchanged"]:
                raise ValueError("Carved mountain domain changed")''')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: v13 preserves accepted carved-domain ownership with the existing exemption/taper; see pinned patcher.\n'+body
    out=here/'l3_mountain_interiors_v13.py';assert not out.exists()
    with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
