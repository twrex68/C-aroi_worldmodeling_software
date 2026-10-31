"""Extend the same runner selector for an observational inline sample argument."""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'c1_s12_medium_chain_v40.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='b29353c4c77489bde84950d4f3d7618f99cd4c724b916f3b11389bb4f57a8b22'
 body=p.read_text(encoding='utf8');old="    parent=cmd.copy()\n    for flag in ('--native-source'"
 assert body.count(old)==1
 body=body.replace(old,"    parent=cmd.copy()\n    if '--detail-samples' in parent:\n        i=parent.index('--detail-samples');del parent[i:i+2]\n    for flag in ('--native-source'",1)
 ast.parse(body);out=here/'c1_s12_medium_chain_v41.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
