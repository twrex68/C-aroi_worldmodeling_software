"""Preserve the author's complete recovery, commitment and architecture ruling."""
import collections,csv,hashlib,io,json
from world_model.obligations import declared
from world_model.safe_io import file_identity,write_new_json
from world_model.evidence.wa33.common import dispatch
QUOTE="The three-family rebuild is still the task. Proceed with implementing the architecture and producing actual terrain at the approved F3 quality, preserving my rulings and committing the working code."

def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder=a.root/'ChatGPT/world_model/obligations';registry=folder/'REGISTRY.json';flat=folder/'REGISTRY.csv'
    raw=registry.read_bytes();csvraw=flat.read_bytes();old=json.loads(raw)
    assert len(old['obligations'])==442
    assert hashlib.sha256(raw).hexdigest()=='2082f112a4918cb70934f22cb778b0f5241038b2d261d2aa1dbaab7d7f728e9b'
    (a.out/'REGISTRY-BEFORE.json').write_bytes(raw);(a.out/'REGISTRY-BEFORE.csv').write_bytes(csvraw)
    relative='ChatGPT/world_model/obligations/records/THREE_FAMILY_IMPLEMENTATION_2026-11-30.md';source=a.root/relative
    source.write_text('# Implement the three-family terrain rebuild, 30 November 2026\n\n> '+QUOTE+'\n\nPreserve and commit the complete code that generates approved terrain forms. Recover F3 as the quality baseline for the actual three-family rebuild. Study the scientific and software sources and design the shared mechanical terrain model and district differences around the full project goals. This reiterates implementation and actual terrain delivery, and explicitly authorizes scoped local commits. It preserves every specific terrain, source-use, navigation, storage and approval ruling. It accepts no new terrain and releases no production expansion or publication. The previous frozen-template and inadequate replacement-simulation diagnostics are not production inputs.\n',encoding='utf-8')
    row=dict(obligation_id='OBL-20261130-THREE-FAMILY-IMPLEMENTATION',source_id='AUTHOR-20261130-THREE-FAMILY-IMPLEMENTATION',date='2026-11-30',sheets=['world','lp'],
        source_file=relative,source_line=3,place='Shared terrain architecture, approved construction preservation and three-family rebuild',
        decision='Recover the full approved F3 producer; preserve and commit approved construction code; architect a coherent mechanical terrain model with class-specific materials and histories; rebuild all three families to the approved quality without stopping at inferior diagnostic exports.',
        values=['complete F3 construction retained as quality baseline','scoped preservation commits authorized','general interacting mechanical model and district-class differences','all terrain rulings survive','inferior diagnostic export is not completion'],
        author_verbatim=QUOTE,status='CURRENT',status_reason='Explicit recovery, preservation and architecture instruction; specific rulings survive.',
        amended_by=None,carrier='STANDING_RULE',carrier_evidence=relative,
        locator=dict(type='bbox',yxyx=[0,0,7572,8192],note='Engineering and general terrain architecture; no geography or authored height change.'),
        named_artifacts=[relative],cited_in_governing=['AUTHOR-20261130-THREE-FAMILY-IMPLEMENTATION'],preserves_specific_terrain_rulings=True)
    current=json.loads(raw);current['obligations'].append(row);rows=current['obligations']
    current['meta']['counts']=dict(status=dict(collections.Counter(r['status'] for r in rows)),
        carrier=dict(collections.Counter(r['carrier'] for r in rows if r['carrier'])),with_machine_locator=sum(bool(r['locator']) for r in rows),
        current_by_sheet=dict(collections.Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets'])))
    registry.write_bytes((json.dumps(current,indent=1,ensure_ascii=False)+'\n').replace('\n','\r\n').encode())
    header=next(csv.reader(io.StringIO(csvraw.decode())));line=io.StringIO(newline='')
    csv.DictWriter(line,fieldnames=header,extrasaction='ignore').writerow(dict(row,sheets=' '.join(row['sheets']),values='; '.join(row['values']),has_locator=True))
    flat.write_bytes(csvraw+line.getvalue().encode())
    assert json.loads(registry.read_bytes())['obligations'][:-1]==old['obligations']
    with flat.open(encoding='utf-8',newline='') as f:csvrows=list(csv.DictReader(f))
    assert len(csvrows)==443 and csvrows[-1]['author_verbatim']==QUOTE
    step=dict(previous_registry_sha256=hashlib.sha256(raw).hexdigest(),current_registry_sha256=file_identity(registry)['sha256'],
        prior_counts=old['meta']['counts'],prior_serialization=dict(indent=1,ensure_ascii=False,newline='\r\n',trailing_newline=True),
        row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        obligation_id=row['obligation_id'],source_file=relative,source_line=3,author_verbatim=QUOTE,source_identity=file_identity(source))
    target=folder/'records/THREE_FAMILY_IMPLEMENTATION_REGISTRY_APPEND_2026-11-30.json'
    write_new_json(target,dict(schema='exact-process-registry-append-chain-v1',steps=[step],purpose='Approved construction preservation and coherent terrain architecture, no terrain acceptance.'))
    write_new_json(a.out/'AUTHORITY.json',dict(rows=443,registry=file_identity(registry),append_record=file_identity(target),all_prior_442_rows_preserved=True,csv_verbatim_readback=True))
    print('Recovery and architecture ruling saved verbatim; all 442 prior rulings preserved.')

if __name__=='__main__':dispatch(main)
