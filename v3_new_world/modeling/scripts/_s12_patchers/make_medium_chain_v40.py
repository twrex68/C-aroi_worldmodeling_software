"""Bind new route/spill flags and independent saved gates in the same runner.
REUSE CHECK: v39 already verifies/reuses stages and hashes all inputs. Extend
its selectors and allow an explicit stop after a verified qualification stage.
"""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'c1_s12_medium_chain_v39.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='aa1f60127785187942b44527c62c4e342758efca834b981da21e3b388823bdf9'
 body=p.read_text(encoding='utf8')
 body=body.replace("'--preserve-carved-domain'):","'--preserve-carved-domain','--preserve-source-routes'):")
 body=body.replace("('--input-descent','--require-joins'):","('--input-descent','--require-joins','--preserve-spill'):")
 body=body.replace('bed_full_contacts_20261030_v2','bed_full_contacts_20261031_v3')
 old="        print(f'== VERIFIED {name}; visual/final acceptance pending',flush=True)"
 assert body.count(old)==1;body=body.replace(old,old+"\n        if cfg.get('stop_after')==name:\n            print(f'== QUALIFICATION STOP after verified {name}; later stages unexecuted',flush=True)\n            return")
 ast.parse(body);out=here/'c1_s12_medium_chain_v40.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
