"""Carry the eight-area qualification inventory without altering frozen manifests.
REUSE CHECK: manifest v2 retains all stage pins and identities. Only the current
source-bank inventory changes; identity validation is not source admission.
"""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[4]; profiles=root/'ChatGPT/world_model/profiles'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
source=profiles/'lp_production_manifest_v2.json';doc=read(source)
cycle=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
bank=doc['reference_banks'][0]
bank['scope']='Eight author-specified district-category candidates for the 10 November qualification and exclusion review. Pending confirm plates; no source admission or production release.'
bank['qualification_status']='pending_author_confirm_plates'
identities={r['path']:r for r in doc['local_assets']}
def identity(path):
    path=Path(path);relative=path.relative_to(root).as_posix()
    with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    if relative not in identities:
        row=dict(path=relative,sha256=digest);doc['local_assets'].append(row);identities[relative]=row
    assert identities[relative]['sha256']==digest
    return dict(path=relative,sha256=digest)
updates={}
for row in read(cycle/'trio_widened_readback_20261109/READBACK.json')['references']:
    item=identity(row['saved_grid']);assert item['sha256']==row['saved_grid_sha256'];updates[row['id']]=item
iowa=read(cycle/'iowa_grid_readback_20261109/READBACK.json');updates['iowa_till']=identity(iowa['saved_grid'])
assert updates['iowa_till']['sha256']==iowa['saved_grid_sha256']
nz=read(cycle/'linz_grid_readback_20261110_r4/out/READBACK.json')['grids']['view']
updates['nz_southland_downs']=identity(nz['path']);assert updates['nz_southland_downs']['sha256']==nz['sha256']
for row in bank['examples']:
    if row['id'] in updates:row['assets']=[updates[row['id']]]
for name in ['iowa_till','nz_southland_downs']:bank['examples'].append(dict(id=name,assets=[updates[name]]))
assert len(bank['examples'])==8
doc['reference_inventory_revision']=dict(date='2026-11-10',authority='LP_E024_QUALIFICATION_ROUND_2026-11-10.md',
    parent_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    meaning='Candidate identities only. Existing scientific gates remain unresolved; historical local assets retained.')
target=profiles/'lp_production_manifest_v3.json'
with target.open('x',encoding='utf-8',newline='\n') as f:json.dump(doc,f,indent=2,ensure_ascii=False);f.write('\n')
assert read(target)==doc
