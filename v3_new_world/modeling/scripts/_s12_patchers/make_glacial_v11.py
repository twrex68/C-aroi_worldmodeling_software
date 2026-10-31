"""Bind installed glacial v10 to native source ownership, opt in only.
REUSE CHECK: v10 owns glacial equations and historical ice inputs; source
support v15 validates current masks. No pilot-tree producer or new ice source.
"""
import ast,hashlib,os
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
EXPECTED='9f14efd598b49d7a49da3134c06a1467afe9c0b41bcdb025d14d10cf816cfed3'
def main():
    p=HERE/'l3_glacial_v10.py';assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    ap.add_argument("--field", required=True)',
           '    ap.add_argument("--field", required=True)\n    ap.add_argument("--native-source", action="store_true")')
    change('    dom = np.load(Path(a.lem) / f"{slug}_lem_domain.npy")',
           '''    dom = np.load(Path(a.lem) / f"{slug}_lem_domain.npy")
    native = None
    if a.native_source:
        import l3_source_support_v15 as SOURCE
        native = SOURCE.native_downstream_field(F, sw, zD)
        cls = native["cls"]
        prot = prot | native["held"]
        # The verified pass route and crest/ramp masks are source-held geometry.
        routes_path = Path(a.lem) / "pass_routes_v19.json"
        if routes_path.exists():
            for route in json.loads(routes_path.read_text(encoding="utf8")):
                prot[route["y"], route["x"]] = True
        frame_path = Path(a.lem) / "pass_frame_v19.npz"
        if frame_path.exists():
            with np.load(frame_path) as frame: prot |= frame["crest"] | frame["released"]''')
    change('    out.mkdir(parents=True)\n    np.save(out / f"{slug}_glacial.npy", z32)',
           '''    if native is not None:
        rep["native_source"] = native["summary"]
        rep["native_source_gates"] = SOURCE.check_native_downstream(native, zD.astype(np.float32), z32)
    out.mkdir(parents=True)
    np.save(out / f"{slug}_glacial.npy", z32)''')
    ast.parse(body);restored=body
    for old,new in reversed(edits):assert restored.count(new)==1;restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: v11 extends installed v10 only with opt-in native ownership; see make_glacial_v11.py.\n'+body
    out=HERE/'l3_glacial_v11.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
