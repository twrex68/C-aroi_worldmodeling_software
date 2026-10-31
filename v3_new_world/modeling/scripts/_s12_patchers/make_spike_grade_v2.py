"""Opt-in current source masks for installed spike grade v1.
REUSE CHECK: retain find_spikes and the harmonic grade exactly; bound its
existing writes by native held cells and source minima, with separate reports
for protected findings. No reclassification of held ground as a mountain.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_spike_grade_v1.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='767ac2706c5e06321cf7c1d4926af1489c409029993f55691e6ad973553e0254'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    a = ap.parse_args()', '''    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--field")
    ap.add_argument("--lem")
    a = ap.parse_args()''')
    change('    water = np.isin(cls, WATER_CLASSES) | (lake_id > 0)', '''    native=None
    if a.native_source:
        if not a.field or not a.lem:raise ValueError("Native spike grade needs field and pass metadata")
        import l3_source_support_v15 as NATIVE
        with np.load(Path(a.field)/f"{a.slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,np.s_[:,:],z)
        cls,lake_id=native["cls"],native["lake"]
        routes=Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):native["held"][r["y"],r["x"]]=True
        frame=Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f:native["held"]|=f["crest"]|f["released"]
    water = np.isin(cls, WATER_CLASSES) | (lake_id > 0)
    if native is not None:water |= native["water"]''')
    change('    fixed = [s for s in spikes if not s["in_stamp"]]', '''    if native is not None:
        for s in spikes:
            y0,y1,x0,x1=s["box"]
            s["native_held"]=bool((native["held"][y0:y1,x0:x1]&(lab[y0:y1,x0:x1]==s["label"])).any())
    fixed = [s for s in spikes if not s["in_stamp"] and not s.get("native_held",False)]''')
    change('            zf[y0:y1, x0:x1] = grade(zf, land, s["box"], comp)', '''            graded = grade(zf, land, s["box"], comp)
            if native is not None:graded=np.maximum(graded,native["minimum"][y0:y1,x0:x1])
            zf[y0:y1, x0:x1] = graded''')
    change('        np.save(dst, zf)', '''        if native is not None:NATIVE.check_native_downstream(native,z,zf)
        np.save(dst, zf)''')
    change('    changed = zf != z', '''    native_gates=NATIVE.check_native_downstream(native,z,zf) if native is not None else None
    changed = zf != z''')
    change('               spikes_found=len(spikes),', '               native_source_gates=native_gates, spikes_found=len(spikes),')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: opt-in source ownership; see make_spike_grade_v2.py.\n'+body
    out=here/'l3_spike_grade_v2.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
