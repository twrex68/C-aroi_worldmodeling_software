"""Native source interface and explicit repaired input for installed seam v7.
REUSE CHECK: v7 owns ETOPO-calibrated grading and drainage repair; source support
v15 owns wet/ID/datum validation. The pilot-tree v8 still reads legacy classes.
Extend this installed line, retaining every inherited equation and default.
"""
import ast,hashlib,os
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
EXPECTED='23065ff8a39a3796814711fa5f857c7b9c9d59a95ccc4f4d20e6fc2303a6af38'
def main():
    p=HERE/'l3_seam_grade_v7.py';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('def build_units(cls, lake, F, sw, z_rec, kinds_by_index, say):',
           'def build_units(cls, lake, F, sw, z_rec, kinds_by_index, say, explicit_water=None):')
    change('    water = np.isin(cls, (0, 1, 2, 3)) | (lake > 0)\n    land = ~water',
           '    water = np.isin(cls, (0, 1, 2, 3)) | (lake > 0)\n    if explicit_water is not None: water |= explicit_water\n    land = ~water')
    change('    ap.add_argument("--lem", required=True)',
           '    ap.add_argument("--lem", required=True)\n    ap.add_argument("--native-source", action="store_true")\n    ap.add_argument("--input-heights", default=None, help="verified local repair; retain original Stage D metadata")')
    change('    z_in = np.load(lem / f"{slug}_lem.npy")',
           '    if a.input_heights and not a.native_source: raise SystemExit("Repaired input requires native source binding")\n    z_in = np.load(Path(a.input_heights) if a.input_heights else lem / f"{slug}_lem.npy")')
    change('    cls = P["cls"][sw]; lake = P["lake_id"][sw]',
           '    cls = P["cls"][sw]; lake = P["lake_id"][sw]\n    native = None\n    if a.native_source:\n        import l3_source_support_v15 as SOURCE\n        native = SOURCE.native_downstream_field(F, sw, z_in)\n        cls, lake = native["cls"], native["lake"]')
    change('    table = json.loads((fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))',
           '    if native is not None: z_rec = native["reference"].astype(z_rec.dtype)\n    table = json.loads((fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))')
    change('    cc, U, ucls, usub, land, water = build_units(cls, lake, F, sw, z_rec, kinds, say)',
           '    cc, U, ucls, usub, land, water = build_units(cls, lake, F, sw, z_rec, kinds, say,\n        explicit_water=native["water"] if native is not None else None)')
    change('    frozen |= held_pass',
           '    frozen |= held_pass\n    if native is not None: frozen |= native["held"]')
    change('    np.save(out / f"{slug}_seam_graded.npy", z)',
           '    if native is not None:\n        rep["native_source"] = native["summary"]\n        rep["native_source_gates"] = SOURCE.check_native_downstream(native, z_in, z)\n        rep["input_height_override"] = a.input_heights\n    np.save(out / f"{slug}_seam_graded.npy", z)')
    ast.parse(body)
    restored=body
    for old,new in reversed(edits):assert restored.count(new)==1;restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: v8 extends installed v7 source ownership and repaired-height input; see parent-pinned make_seam_grade_v8.py.\n'+body
    out=HERE/'l3_seam_grade_v8.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
