"""Carry native dry-shore bounds before the existing glacial drainage check.
REUSE CHECK: extend installed v11 ownership binding and its existing lower
bound, leaving the glacial equations/ice sources and null branch unchanged.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_glacial_v11.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='bca4445883a44a8236355065fe5ea021f2ea857d659848a3708de356a208e674'
    parent=p.read_text(encoding='utf8');old='    z = np.maximum(z, np.minimum(zD, 1.0))'
    new=old+'\n    if native is not None: z = np.maximum(z, native["minimum"])'
    assert parent.count(old)==1;body=parent.replace(old,new);assert body.replace(new,old)==parent;ast.parse(body)
    body='# REUSE CHECK: native floor before existing glacial drainage; see make_glacial_v12.py.\n'+body
    out=here/'l3_glacial_v12.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
