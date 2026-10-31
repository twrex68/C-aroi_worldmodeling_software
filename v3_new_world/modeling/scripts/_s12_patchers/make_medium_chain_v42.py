"""Bind the opt-in incision-allocation argument through the existing selector."""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'c1_s12_medium_chain_v41.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='67fa4a45c26cca34735b9ab10d0d151090fb8d6ee49da7a9a52281d8ba01844e'
 body=p.read_text(encoding='utf8');old="    if '--detail-samples' in parent:\n        i=parent.index('--detail-samples');del parent[i:i+2]"
 assert body.count(old)==1;body=body.replace(old,"    for value_flag in ('--detail-samples','--plain-scale-shares'):\n        if value_flag in parent:\n            i=parent.index(value_flag);del parent[i:i+2]",1)
 ast.parse(body);out=here/'c1_s12_medium_chain_v42.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
