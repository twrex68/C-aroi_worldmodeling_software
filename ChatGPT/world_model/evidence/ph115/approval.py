"""Record the exact installation approval without changing terrain authority."""
import collections,csv,hashlib,io,json
from world_model.obligations import declared
from world_model.safe_io import file_identity,write_new_json
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder=a.root/'ChatGPT/world_model/obligations'
    registry=folder/'REGISTRY.json';flat=folder/'REGISTRY.csv'
    raw=registry.read_bytes();csvraw=flat.read_bytes();old=json.loads(raw)
    assert len(old['obligations'])==440
    assert hashlib.sha256(raw).hexdigest()=='f4487872bdb9f20d07c1ef2dcff1eb2a8f39b66174d988fd051a933573998b0b'
    (a.out/'REGISTRY-BEFORE.json').write_bytes(raw)
    (a.out/'REGISTRY-BEFORE.csv').write_bytes(csvraw)
    quote='landlab installation is approved'
    relative='ChatGPT/world_model/obligations/records/LANDLAB_INSTALL_APPROVAL_2026-11-29.md'
    source=a.root/relative
    source.write_text('# Landlab installation approval, 29 November 2026\n\n> '+quote+'\n\nAuthorizes the surfaced isolated Landlab installation on F:/LP-terrain. This resolves the installation permission only. All terrain quality, source-use, resource and production approval requirements survive. No terrain is accepted.\n',encoding='utf-8')
    row=dict(obligation_id='OBL-20261129-LANDLAB-INSTALL-APPROVAL',source_id='AUTHOR-20261129-LANDLAB-INSTALL-APPROVAL',
        date='2026-11-29',sheets=['lp'],source_file=relative,source_line=3,
        place='Isolated LP process-model software environment',
        decision='Install the surfaced Landlab environment on F:/LP-terrain. This is software installation approval only.',
        values=['isolated Landlab installation approved','all terrain and production requirements survive'],
        author_verbatim=quote,status='CURRENT',status_reason='Exact explicit installation approval.',amended_by=None,
        carrier='STANDING_RULE',carrier_evidence=relative,
        locator=dict(type='bbox',yxyx=[0,0,7572,8192],note='Software permission only; no geographic or height change.'),
        named_artifacts=[relative],cited_in_governing=['AUTHOR-20261129-LANDLAB-INSTALL-APPROVAL'],preserves_specific_terrain_rulings=True)
    current=json.loads(raw);current['obligations'].append(row);rows=current['obligations']
    current['meta']['counts']=dict(status=dict(collections.Counter(r['status'] for r in rows)),
        carrier=dict(collections.Counter(r['carrier'] for r in rows if r['carrier'])),
        with_machine_locator=sum(bool(r['locator']) for r in rows),
        current_by_sheet=dict(collections.Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets'])))
    registry.write_bytes((json.dumps(current,indent=1,ensure_ascii=False)+'\n').replace('\n','\r\n').encode())
    header=next(csv.reader(io.StringIO(csvraw.decode())));line=io.StringIO(newline='')
    csv.DictWriter(line,fieldnames=header,extrasaction='ignore').writerow(dict(row,sheets=' '.join(row['sheets']),values='; '.join(row['values']),has_locator=True))
    flat.write_bytes(csvraw+line.getvalue().encode())
    assert json.loads(registry.read_bytes())['obligations'][:-1]==old['obligations']
    with flat.open(encoding='utf-8',newline='') as f:csvrows=list(csv.DictReader(f))
    assert len(csvrows)==441 and csvrows[-1]['author_verbatim']==quote
    step=dict(previous_registry_sha256=hashlib.sha256(raw).hexdigest(),current_registry_sha256=file_identity(registry)['sha256'],
        prior_counts=old['meta']['counts'],prior_serialization=dict(indent=1,ensure_ascii=False,newline='\r\n',trailing_newline=True),
        row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        obligation_id=row['obligation_id'],source_file=relative,source_line=3,author_verbatim=quote,source_identity=file_identity(source))
    target=folder/'records/LANDLAB_INSTALL_REGISTRY_APPEND_2026-11-29.json'
    write_new_json(target,dict(schema='exact-process-registry-append-chain-v1',steps=[step],purpose='Installation approval only; no terrain acceptance.'))
    write_new_json(a.out/'APPROVAL.json',dict(rows=441,registry=file_identity(registry),append_record=file_identity(target),all_prior_440_rows_preserved=True,csv_verbatim_readback=True))
    print('Installation approval preserved verbatim; 441 rows, prior 440 unchanged.')

if __name__=='__main__':dispatch(main)
