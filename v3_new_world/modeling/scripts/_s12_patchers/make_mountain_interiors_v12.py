"""Bind installed interior stages to current native water and held geometry.
REUSE CHECK: interiors v11 already owns floor/pass/outlet operations; source
support v15 validates current water, floors and beds. Extend those operation
masks and lower bounds; retain the existing geometry, equations and recipes.
The opt-in branch never relabels protected ground as ocean. Explicitly authored
lake bodies are excluded from the old R12 re-levelling operation at entry.
"""
import ast, hashlib, os
from pathlib import Path

def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_mountain_interiors_v11.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='ce707ebb11c78cfe424ec683fec9c9d82ac88fb32303598f9478e2cc50d69de1'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    a = ap.parse_args()', '''    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--lem", help="Verified source metadata for held passes")
    a = ap.parse_args()''')
    change('    full_shape = pk["cls"].shape', '''    native = None
    if a.native_source:
        import l3_source_support_v15 as NATIVE
        if not a.lem: raise ValueError("Native interiors require verified pass metadata")
        with np.load(cnpz) as field:
            native = NATIVE.native_downstream_field(field, np.s_[y0:y0+H,x0:x0+W], Z_in)
        cls, lake_id = native["cls"], native["lake"]
        hard = native["held"].copy()
        routes = Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):
                yy,xx=np.asarray(r["y"])-y0,np.asarray(r["x"])-x0
                take=(yy>=0)&(yy<H)&(xx>=0)&(xx<W);hard[yy[take],xx[take]]=True
        frame = Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f: hard |= crop(f["crest"] | f["released"])
        a._native_held=hard; a._native_minimum=native["minimum"]
        a._native_fixed_lakes=set(int(i) for i in np.unique(lake_id[hard]) if i>0)
        native["held"]=hard
    full_shape = pk["cls"].shape''')
    change('    # exemptions (R123-3 / R121-2)', '''    if native is not None:
        water |= native["water"]
        land &= ~water
        mtn &= land
    # exemptions (R123-3 / R121-2)''')
    # Capture actual stay-low geography before adding held mountain/pass masks.
    change('    no_wall = np.isin(cls, [OCEAN]) | ((exempt & ~(lake_id > 0)))', '''    no_wall = np.isin(cls, [OCEAN]) | ((exempt & ~(lake_id > 0)))
    if native is not None:
        no_wall |= native["water"]
        exempt |= native["held"]''')
    change('    applied = land & ~exempt', '''    if hasattr(args,"_native_minimum"):
        Zout_f = np.maximum(Zout_f,args._native_minimum)
    applied = land & ~exempt''')
    change('    for li in range(1, int(lake_id.max()) + 1):', '''    for li in range(1, int(lake_id.max()) + 1):
        if li in getattr(args,"_native_fixed_lakes",set()):
            all_lakes.append(dict(id=int(li),native_authored_level_retained=True))
            continue''')
    change('                n_short = int(short.sum())', '''                if hasattr(args,"_native_held"):
                    short &= ~args._native_held[ya:yb,xa:xb]
                n_short = int(short.sum())''')
    change('        Zl[mloc] = nz[mloc]', '''        writable = mloc
        if hasattr(args,"_native_held"):
            writable = mloc & ~args._native_held[ya:yb,xa:xb]
            nz = np.maximum(nz,args._native_minimum[ya:yb,xa:xb])
        Zl[writable] = nz[writable]''')
    change('        touched[ya:yb, xa:xb] |= mloc', '        touched[ya:yb, xa:xb] |= writable')
    change('        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,', '''        operation_land = land & ~native["held"] if native is not None else land
        Z = basin_outlets(Z, operation_land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,''')
    change('            final_local = np.minimum(sub, newsub)', '''            final_local = np.minimum(sub, newsub)
            if hasattr(args,"_native_minimum"):
                final_local = np.maximum(final_local,args._native_minimum[ya+y1:ya+y2,xa+x1:xa+x2])''')
    change('                    cap = shifted + maxdiff', '''                    cap = shifted + maxdiff
                    if hasattr(args,"_native_minimum"):
                        cap = np.maximum(cap,args._native_minimum[ya:yb,xa:xb])''')
    change('    out_sha = sha_arr(Z)', '''    if native is not None:
        report["native_source"] = native["summary"]
        report["native_source_gates"] = NATIVE.check_native_downstream(native,Z_in,Z)
        report["native_fixed_lakes"] = sorted(a._native_fixed_lakes)
    out_sha = sha_arr(Z)''')
    ast.parse(body);restored=body
    for old,new in reversed(edits): restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: opt-in native ownership in installed interior operations; see make_mountain_interiors_v12.py.\n'+body
    out=here/'l3_mountain_interiors_v12.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
