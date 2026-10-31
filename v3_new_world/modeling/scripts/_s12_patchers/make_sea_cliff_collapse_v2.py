"""Native source ownership for installed cliff collapse; same talus equation.
REUSE CHECK: v1 already owns coastal classification and collapse. Add explicit
flowing water to its channel category, retain pool IDs and actual lake levels,
and bound writes by native held cells/minima. Reuse identical parent compiled
kernels to avoid a redundant cache family. No change with the option disabled.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_sea_cliff_collapse_v1.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='7f441245794c42ae1fd23205c13437ba4fad3c2e70a7325c21ec844140b48d66'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('def coastal_classes(cls, lake_id, z):','def coastal_classes(cls, lake_id, z, explicit_water=None):')
    change('    near_ocean = land & ndimage.binary_dilation(ocean, S8)', '''    if explicit_water is not None:
        chan |= explicit_water & ~ocean & ~fjord & ~lake
        land &= ~explicit_water
    near_ocean = land & ndimage.binary_dilation(ocean, S8)''')
    change('    a = ap.parse_args()', '''    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--lem")
    a = ap.parse_args()''')
    change('    limit, tn = float(a.limit_m), float(np.tan(np.radians(a.talus_deg)))', '''    native=None
    if a.native_source:
        if not a.field or not a.lem:raise ValueError("Native collapse needs field and pass metadata")
        import l3_source_support_v15 as NATIVE
        with np.load(Path(a.field)/f"{slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,np.s_[:,:],z)
        cls,lake_id=native["cls"],native["lake"]
        routes=Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):native["held"][r["y"],r["x"]]=True
        frame=Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f:native["held"]|=f["crest"]|f["released"]
    limit, tn = float(a.limit_m), float(np.tan(np.radians(a.talus_deg)))''')
    change('    water = wk > 0', '    if native is not None:wk[native["wet"]&(wk==0)]=K_CHAN\n    water = wk > 0')
    change('    land, kinds = coastal_classes(cls, lake_id, z)', '    land, kinds = coastal_classes(cls, lake_id, z, native["wet"] if native is not None else None)')
    change('    target = np.maximum(ceil, floor_c)', '''    if native is not None:
        zone_c &= ~native["held"][cys,cxs]
        floor_c = np.maximum(floor_c,native["minimum"][cys,cxs])
    target = np.maximum(ceil, floor_c)''')
    change('    z_new[ly, lx] = newv', '''    z_new[ly, lx] = newv
    native_gates=NATIVE.check_native_downstream(native,z,z_new) if native is not None else None''')
    change('               not_collapsed_above_talus=not_collapsed, depressions=dep, gates=gates,', '               native_source_gates=native_gates, not_collapsed_above_talus=not_collapsed, depressions=dep, gates=gates,')
    change('if __name__ == "__main__":\n    main()', 'from l3_sea_cliff_collapse_v1 import _evaluate, _frame, _step_lengths\n\nif __name__ == "__main__":\n    main()')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: native ownership in existing collapse; see make_sea_cliff_collapse_v2.py.\n'+body
    out=here/'l3_sea_cliff_collapse_v2.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
