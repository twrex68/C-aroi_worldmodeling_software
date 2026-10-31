"""Bind installed plains v11 to the qualified current source, opt in.
REUSE CHECK: v11 already carries native reference/minimum and sparse physical
lake fields; extend those interfaces, not the plains equations or recipes.
Legacy Riftlands/cliff releases retain their original predicates but cannot
release current water, fixed banks, valley controls, islands or shaped passes.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_plains_stage_v11.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='37dc2db137b71188d6a57d3324cf0a4f70bede4f7850ca651ff825c6d8980d29'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    ap.add_argument("--field", required=True)','    ap.add_argument("--field", required=True)\n    ap.add_argument("--native-source", action="store_true")')
    change('    touched = np.load(Path(a.glacial) / f"{slug}_glacial_touched.npy")','''    touched = np.load(Path(a.glacial) / f"{slug}_glacial_touched.npy")
    native = None
    if a.native_source:
        import l3_source_support_v15 as NATIVE
        native = NATIVE.native_downstream_field(F, sw, zE)
        cls, lake_id = native["cls"], native["lake"]
        hard = native["water"] | native["island"] | outl | F["source_fixed_bank"][sw] | F["source_valley_active"][sw]
        routes = Path(a.lem) / "pass_routes_v19.json"
        if routes.exists():
            for route in json.loads(routes.read_text(encoding="utf8")): hard[route["y"],route["x"]] = True
        frame = Path(a.lem) / "pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f: hard |= f["crest"] | f["released"]
        protC = protC | hard''')
    change('    protF = (protC & ~released) | dom | touched','    if native is not None: released &= ~hard\n    protF = (protC & ~released) | dom | touched')
    change('    water = np.isin(cls, (0, 1, 2))\n    say(f"held','    water = np.isin(cls, (0, 1, 2))\n    if native is not None: water |= native["water"]\n    say(f"held')
    change('        clsF = P["cls"]', '        clsF = F["source_cls"] if native is not None else P["cls"]')
    change('        cls_full = P["cls"]; landF = ~np.isin(cls_full, (0, 1, 2)) & (P["lake_id"] == 0)',
           '        cls_full = F["source_cls"] if native is not None else P["cls"]; landF = ~np.isin(cls_full, (0, 1, 2)) & ((F["source_lake_id"] if native is not None else P["lake_id"]) == 0)\n        if native is not None: landF &= ~F["source_selected_water"]')
    change('        rec_prot = (protC & ~released) & ~cliff','        rec_prot = (protC & ~released) & ~cliff\n        if native is not None: rec_prot |= hard')
    change('    if a.physical_lake_approval is not None:\n        approval = Path(a.physical_lake_approval).resolve()',
           '    if a.physical_lake_approval is not None:\n        if native is not None: raise ValueError("Use one verified physical source, not two competing bed bindings")\n        approval = Path(a.physical_lake_approval).resolve()')
    change('    # ---- gates and measures\n    dzr = z.astype(np.float64) - z_rec','''    if native is not None:
        wet = native["wet"]
        physical_lakes = dict(flat_index=np.flatnonzero(wet),
            feature_id=F["source_water_feature_id"][sw][wet],
            water_body_code=F["source_water_body_code"][sw][wet],
            water_surface_m=F["source_water_surface_m"][sw][wet],
            bed_elevation_m=F["source_water_bed_m"][sw][wet],
            depth_m=F["source_water_depth_m"][sw][wet])
        lb[wet] = physical_lakes["depth_m"].astype(lb.dtype)
        effective = dict(native)
        effective["held"] = (native["held"] & ~released & ~cliff) | hard
        rep["native_source"] = native["summary"]
        rep["native_source_gates"] = NATIVE.check_native_downstream(effective, zE, z)
        rep["native_legacy_release"] = dict(rift_cells=int(released.sum()),
            cliff_candidates=int((cliff & native["held"] & ~hard).sum()),
            effective_held_cells=int(effective["held"].sum()),hard_held_cells=int(hard.sum()))
        rep["native_physical_water"] = dict(cells=int(wet.sum()),source=str(Path(a.field)),
            physical_float64_retained=True,render_depth_float32=True)
    # ---- gates and measures
    dzr = z.astype(np.float64) - z_rec''')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: opt-in current native ownership and physical beds; see make_plains_stage_v12.py.\n'+body
    out=here/'l3_plains_stage_v12.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
