"""Separate native held-height gates from the inherited recipe reference.
REUSE CHECK: v12 already owns current source and physical beds. The prepared
Stage E has 29,489 protected cells legitimately different from the old recipe
reference, but zero selected-water differences. Gate held terrain against its
verified incoming height; retain raw reference differences. Bind channel masks
to current source geography before operations. Default recipe/gates unchanged.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_plains_stage_v12.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='8835f155d1d2edec2c8e8757443c2fc4ab526ca3cca3cfd2d0265820daf1116b'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    ap.add_argument("--native-source", action="store_true")','    ap.add_argument("--native-source", action="store_true")\n    ap.add_argument("--no-plate", action="store_true")')
    change('    chan_mask = aux["chan_mask"][sw]; cliff = aux["cliff_arcs"][sw]', '''    chan_mask = aux["chan_mask"][sw]; cliff = aux["cliff_arcs"][sw]
    if native is not None:
        chan_mask = (cls == 3) | (native["wet"] & (lake_id == 0) & ~np.isin(cls,(0,1,2)))
        hard |= chan_mask
        protC |= hard''')
    change('        rep["native_source"] = native["summary"]', '''        physical_lakes["effective_held_release_flat_index"]=np.flatnonzero(native["held"]&~effective["held"])
        rep["native_source"] = native["summary"]''')
    change('    net, _ = F5.network_stats(z, geom, outlets, 40.0)', '''    if native is not None:
        rep["legacy_reference_gates"]=dict(record_protection_bitexact=g["record_protection_bitexact"],
            chan_bed_bitexact=g["chan_bed_bitexact"],cliffs_bitexact=g["cliffs_bitexact"])
        rep["native_reference_scope"]=dict(protected_input_differences=int(np.count_nonzero(zE[protC]!=z_rec[protC])),
            rule="Recipe reference retained; source-held terrain checked against verified predecessor; legacy releases recorded separately")
        g["record_protection_bitexact"]=bool(np.array_equal(z[effective["held"]],zE[effective["held"]]))
        g["chan_bed_bitexact"]=bool(np.array_equal(z[chan_mask],zE[chan_mask]))
        g["cliffs_bitexact"]=bool(np.array_equal(z[cliff],zE[cliff]))
    net, _ = F5.network_stats(z, geom, outlets, 40.0)''')
    change('    cv.save(out / f"{slug}_v17_sheet_plate.png")', '    if not a.no_plate: cv.save(out / f"{slug}_v17_sheet_plate.png")')
    change('if __name__ == "__main__":\n    main()', 'from l3_plains_stage_v11 import antecedent_carve\n\nif __name__ == "__main__":\n    main()')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: effective native held-height gates, current channels and parent kernel; see make_plains_stage_v13.py.\n'+body
    out=here/'l3_plains_stage_v13.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
