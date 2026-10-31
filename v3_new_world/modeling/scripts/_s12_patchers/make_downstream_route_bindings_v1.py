"""Bind qualified v16 source-route stencils before installed downstream work.
REUSE CHECK: plains/interior/integrity already pass held/locked masks into their
operations. Extend those masks, default off, without changing their equations.
Parent-pinned next versions; no parallel producer or post-hoc route restoration.
"""
import ast,hashlib,os
from pathlib import Path
PARENTS={
 'l3_plains_stage_v13.py':('l3_plains_stage_v14.py','df2f2a8a97679162609381ee95bb624da3f7fb010b8d7d397711fc995dfaa82d'),
 'l3_mountain_interiors_v13.py':('l3_mountain_interiors_v14.py','8c158048ec2ccdc052cc7120fd92c149f0f05f036a0f478214b4d2427a6441eb'),
 'l3_drainage_integrity_v8.py':('l3_drainage_integrity_v9.py','43f68eeca51a55ecf2d447b3af4bae1b3e81a4f508757385ef0ce02f272588a0')}
def main():
 here=Path(__file__).resolve().parents[1]
 for name,(target,digest) in PARENTS.items():
  p=here/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
  parent=p.read_text(encoding='utf8');body=parent;edits=[]
  def change(old,new):
   nonlocal body
   assert body.count(old)==1,(name,old)
   body=body.replace(old,new,1);edits.append((old,new))
  change('    ap.add_argument("--native-source", action="store_true")','    ap.add_argument("--native-source", action="store_true")\n    ap.add_argument("--preserve-source-routes",action="store_true")')
  change('import l3_source_support_v15 as NATIVE','import l3_source_support_v16 as NATIVE')
  if 'plains' in name:
   change('        native = NATIVE.native_downstream_field(F, sw, zE)', '''        native = NATIVE.native_downstream_field(F, sw, zE)
        if a.preserve_source_routes:
            NATIVE.bind_native_routes(native,F,sw,zE,slug,(y0w,x0w))''')
   change('        protC = protC | hard','        if a.preserve_source_routes: hard |= native["route_support"]\n        protC = protC | hard')
   change('        rep["native_source"] = native["summary"]','        rep["native_source"] = native["summary"]\n        if a.preserve_source_routes: rep["prescribed_routes"]=native["route_report"]')
  elif 'interiors' in name:
   change('            native = NATIVE.native_downstream_field(field, np.s_[y0:y0+H,x0:x0+W], Z_in)', '''            native = NATIVE.native_downstream_field(field, np.s_[y0:y0+H,x0:x0+W], Z_in)
            if a.preserve_source_routes:
                NATIVE.bind_native_routes(native,field,np.s_[y0:y0+H,x0:x0+W],Z_in,a.slug,(y0,x0))''')
   change('        report["native_source"] = native["summary"]','        report["native_source"] = native["summary"]\n        if a.preserve_source_routes: report["prescribed_routes"]=native["route_report"]')
  else:
   change('            native=NATIVE.native_downstream_field(field,sw,z0)', '''            native=NATIVE.native_downstream_field(field,sw,z0)
            if a.preserve_source_routes:
                NATIVE.bind_native_routes(native,field,sw,z0,a.slug,(y0w,x0w))''')
   change('        cls,lake_id=native["cls"],native["lake"]','        if a.preserve_source_routes: hard |= native["route_support"]\n        cls,lake_id=native["cls"],native["lake"]')
   change('        rep["native_source"]=native["summary"]','        rep["native_source"]=native["summary"]\n        if a.preserve_source_routes: rep["prescribed_routes"]=native["route_report"]')
  ast.parse(body);restored=body
  for old,new in reversed(edits):restored=restored.replace(new,old,1)
  assert restored==parent
  # Apart from main's optional binding, every scientific function is identical.
  funcs=lambda src:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)}
  a,b=funcs(parent),funcs(body);assert all(a[k]==b[k] for k in a if k!='main')
  out=here/target;assert not out.exists()
  with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
