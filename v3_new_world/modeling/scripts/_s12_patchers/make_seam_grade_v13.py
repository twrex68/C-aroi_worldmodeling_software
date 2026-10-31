"""Gate publication of existing seam-parameter trials without copying terrain.
REUSE CHECK: v12 already has complete grade, ETOPO metrics, drainage and
reports. Extend its publication guard; do not introduce a calibration runner
or change a scientific equation. Reuse identical installed numba kernels to
avoid redundant cache path events in this bounded continuation.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_seam_grade_v12.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='d98e7555cb59343d8169d8198410943d80006ee024bf6f31346be8c981f388e8'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    ap.add_argument("--input-descent", action="store_true", help="Preserve gentler accepted input descent during seam drainage repair")',
           '    ap.add_argument("--input-descent", action="store_true", help="Preserve gentler accepted input descent during seam drainage repair")\n    ap.add_argument("--require-joins", action="store_true", help="Publish only diagnostic report if any seam gate is red")')
    change('    np.save(out / f"{slug}_seam_graded.npy", z)',
           '''    if a.require_joins and not all(v for v in gates.values() if isinstance(v, bool)):
        rep["status"] = "QUALIFICATION_FAILED_NO_TERRAIN_PUBLISHED"
        rep["seconds"] = time.perf_counter() - t0
        (out / "seam_grade_report.json").write_text(json.dumps(rep, indent=1,
            default=lambda o:o.tolist() if hasattr(o,"tolist") else str(o)), encoding="utf8")
        raise SystemExit("Seam qualification gate failed; report retained, terrain not published")
    np.save(out / f"{slug}_seam_graded.npy", z)''')
    change('if __name__ == "__main__":\n    main()',
           'from l3_seam_grade_v12 import _d8_receivers_nb, _accumulate_nb\n\nif __name__ == "__main__":\n    main()')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: publication-only qualification guard and parent kernels; see make_seam_grade_v13.py.\n'+body
    out=here/'l3_seam_grade_v13.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
