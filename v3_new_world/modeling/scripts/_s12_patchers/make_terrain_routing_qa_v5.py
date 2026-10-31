"""Current native source binding for the installed routing QA.
REUSE CHECK: v4 supplies conditioning, routing and raw-rise profile screens.
Retain those equations and L8 provenance; current lake IDs replace legacy IDs.
Explicit flowing water remains a routing node, never a fabricated terminal
lake or ocean outlet. This diagnostic does not certify authored hydraulics.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'c1_terrain_routing_qa_v4.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='d96f81d240560731ed52a8e44789f4adb4684452977c90129e365679b934daeb'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    a = ap.parse_args()', '''    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--no-plates", action="store_true")
    a = ap.parse_args()''')
    change('    sea = np.isin(cls, (0, 1))', '''    native=None
    if a.native_source:
        if not a.field:raise ValueError("Native routing QA needs the verified source field")
        import l3_source_support_v15 as NATIVE
        with np.load(Path(a.field)/f"{a.slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,sw,z)
        cls,lake_id=native["cls"],native["lake"]
    sea = np.isin(cls, (0, 1))''')
    change('    out.mkdir(parents=True)', '''    if native is not None:
        rep["native_source"]=native["summary"]
        rep["native_flowing_water_nodes"]=int((native["wet"]&~sea&~lake).sum())
        rep["native_readback"]=NATIVE.check_native_downstream(native,z,z)
        rep["scope"]="Conditioned-network diagnostic with raw-rise screens; L8 runoff provisional; not final prescribed-network or P3 hydraulics certification"
    out.mkdir(parents=True)''')
    change('    # plate: hillshade + routed network (potential grey, rivers blue, large rivers dark blue) + fill depth (red)', '''    if a.no_plates:
        print(json.dumps({k:rep[k] for k in ("outlets","conditioning","seconds")}))
        return
    # plate: hillshade + routed network (potential grey, rivers blue, large rivers dark blue) + fill depth (red)''')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: native read binding and optional diagnostic-plate suppression; see make_terrain_routing_qa_v5.py.\n'+body
    out=here/'c1_terrain_routing_qa_v5.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
