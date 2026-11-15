"""Verify one final command correction without repeating unchanged link tests."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
sha=lambda b:hashlib.sha256(b).hexdigest()
identity=json.loads((D/'checks_r2/out/IDENTITY.json').read_text())
p=R/'README.md';before=p.read_bytes();assert sha(before)==next(v['sha256'] for v in identity['documents'] if v['path']=='README.md')
old=b'& $modelPython -B -m world_model.production_readiness ChatGPT/world_model/profiles/lp_production_manifest_v4.json'
new=old.replace(b'_v4.json',b'_v6.json');assert before.count(old)==1
after=before.replace(old,new,1);assert (R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json').exists()
p.write_bytes(after);assert p.read_bytes()==after
receipt=dict(path='README.md',before_sha256=sha(before),after_sha256=sha(after),old=old.decode(),new=new.decode(),replacement_count=1,
    markdown_links_unchanged=True,software_unchanged=True,full_suite_rerun=False,reason='Use current immutable v6 planning manifest in the existing validation example.')
with (D/'FINAL_DOC_EDIT.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(receipt,f,indent=2);f.write('\n')
p=D/'close_round.py';s=p.read_text()
old="for row in identity['documents']:assert sha(R/row['path'])==row['sha256'],row['path']"
new="""final_edit=read(D/'FINAL_DOC_EDIT.json')
for row in identity['documents']:
    if row['path']=='README.md':
        assert row['sha256']==final_edit['before_sha256'] and sha(R/row['path'])==final_edit['after_sha256']
    else:assert sha(R/row['path'])==row['sha256'],row['path']"""
assert s.count(old)==1;s=s.replace(old,new)
old="D/'checks_r1/out/FAILURE.txt',D/'EDIT_RECEIPT.json']";assert s.count(old)==1
s=s.replace(old,"D/'checks_r1/out/FAILURE.txt',D/'EDIT_RECEIPT.json',D/'FINAL_DOC_EDIT.json']")
p.write_text(s,encoding='utf-8',newline='\n')
