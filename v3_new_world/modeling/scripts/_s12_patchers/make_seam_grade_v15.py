"""Distinguish increased closure from a basin removed by raising its floor.
REUSE CHECK: v14's support restoration remains correct; its raised-spill screen
also selected already filled, no-longer-closed ground. Require both spill rise
and greater actual closure under the same inherited 0.5 m screen tolerance.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_seam_grade_v14.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='8dee1b3e2c19c0139f05bdea4f14403b3496d7626698f7fa099da9da838eb881'
    body=p.read_text(encoding='utf8')
    old='raised=old_basin & ((filled_out-filled_in)>FILL_DEPTH)'
    new='raised=old_basin & ((filled_out-filled_in)>FILL_DEPTH) & (((filled_out-zo)-(filled_in-zi))>FILL_DEPTH)'
    assert body.count(old)==1;body=body.replace(old,new)
    old='(((fi-z_in[si])>FILL_DEPTH)&((fo-fi)>FILL_DEPTH)).sum()'
    new='(((fi-z_in[si])>FILL_DEPTH)&((fo-fi)>FILL_DEPTH)&(((fo-z[si])-(fi-z_in[si]))>FILL_DEPTH)).sum()'
    assert body.count(old)==1;body=body.replace(old,new);ast.parse(body)
    out=here/'l3_seam_grade_v15.py';assert not out.exists()
    with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
