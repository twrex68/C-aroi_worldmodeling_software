"""Native ownership binding for the installed whole-sheet integrity path.
REUSE CHECK: v7 already has the hybrid flood and source floor interface.
Retain them, including legacy seal-ring release; bind current water and hard
bank/valley/island/pass controls. Local repair mode is untouched.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_drainage_integrity_v7.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='e314ad384ecd85142ea21a4dca5415b9db60d882ea4697668766338a16708b70'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    ap.add_argument("--slug", required=True)', '''    ap.add_argument("--slug", required=True)
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--lem", help="Verified pass metadata")
    ap.add_argument("--no-plate", action="store_true")''')
    change('    water = np.isin(cls, (0, 1, 2)) | (lake_id > 0)', '''    native = None
    if a.native_source:
        if not a.field or not a.lem: raise ValueError("Native integrity needs field and pass metadata")
        import l3_source_support_v15 as NATIVE
        with np.load(Path(a.field)/f"{a.slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,sw,z0)
            hard=native["water"]|native["island"]|field["outlets"][sw]|field["source_fixed_bank"][sw]|field["source_valley_active"][sw]
        cls,lake_id=native["cls"],native["lake"]
        routes=Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):
                yy,xx=np.asarray(r["y"])-y0w,np.asarray(r["x"])-x0w
                take=(yy>=0)&(yy<H)&(xx>=0)&(xx<W);hard[yy[take],xx[take]]=True
        frame=Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f:hard|=(f["crest"]|f["released"])[sw]
    water = np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    if native is not None: water |= native["water"]''')
    change('    # ---- 1 outlets', '''    if native is not None:
        locked |= hard
        native["held"]=(native["held"]&~ring)|hard
    # ---- 1 outlets''')
    change('    out.mkdir(parents=True)\n    np.save(out / f"{a.slug}_elev_integrity.npy", z.astype(z_in.dtype if z_in.dtype == np.float64 else np.float32))', '''    if native is not None:
        rep["native_source"]=native["summary"]
        rep["native_source_gates"]=NATIVE.check_native_downstream(native,z0,z.astype(np.float32))
        rep["native_effective_ring_release_cells"]=int((ring&~hard).sum())
    out.mkdir(parents=True)
    np.save(out / f"{a.slug}_elev_integrity.npy", z.astype(z_in.dtype if z_in.dtype == np.float64 else np.float32))''')
    change('    im.save(out / f"{a.slug}_integrity_plate.png")', '    if not a.no_plate: im.save(out / f"{a.slug}_integrity_plate.png")')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: opt-in native bindings only; see make_drainage_integrity_v8.py.\n'+body
    out=here/'l3_drainage_integrity_v8.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
