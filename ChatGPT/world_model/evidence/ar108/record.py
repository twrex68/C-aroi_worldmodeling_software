"""Record rejection and the author's Boulder County detail benchmark verbatim."""
import collections,csv,hashlib,io,json
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import file_identity,write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder=a.root/'ChatGPT/world_model/obligations';registry=folder/'REGISTRY.json';flat=folder/'REGISTRY.csv'
    before=registry.read_bytes();csvraw=flat.read_bytes();current=json.loads(before)
    assert len(current['obligations'])==435
    assert hashlib.sha256(before).hexdigest()=='b7ac7d6f25629c5567dd5697330451b8621cb9d022d221cae3e4a56c5fb2251e'
    quotes=[
        'these detail targets are still garbage',
        'look at the boulder county gtx files on the computer, those have the right level of detail for mountain front range and canyons',
        'that is an acceptable target',
        'the files should also cover several mountain canyons cutting through from the first mountain layer to the front plains',
        'C:\\Users\\Zakalwe\\Documents\\Claude\\Projects\\Cëaroi Worldbuilding\\Boulder County Hiking Trails']
    relative='ChatGPT/world_model/obligations/records/BOULDER_DETAIL_TARGET_2026-11-29.md'
    text='# Rejected detail targets and Boulder County benchmark, 29 November 2026\n\n'
    for quote in quotes:text+='> '+quote+'\n\n'
    text+=('The rejected targets are cd106 target_r2 and target_r3 and ad107 build_r1 and build_r2. '
        'They cannot propagate as development heights, seeds, restart terrain, qualification or production. '
        'Boulder County terrain is the author-designated detail and naturalness benchmark for mountain fronts and canyons, '
        'including through-canyons emerging onto the front plains. The supplied GPX collection locates that terrain; '
        'the tracks are not themselves a height field or a river-floor survey. '
        'Use corresponding elevation surfaces with their real resolution and provenance. '
        'The benchmark does not authorize copying Earth geometry into LP or changing any LP ruling. '
        'The three-family F3 review remains required before production expansion.\n')
    source=a.root/relative;source.write_text(text,encoding='utf-8')
    specifications=[
        ('DETAIL-TARGET-REJECTION',0,'Reject canyon and alpine detail targets',
         'Author rejects the cd106 and ad107 detail targets. Retain diagnostics, prevent propagation.',
         ['cd106/target_r2','cd106/target_r3','ad107/build_r1','ad107/build_r2']),
        ('BOULDER-DETAIL-BENCHMARK',1,'Boulder County mountain front and canyons',
         'Use the Boulder County terrain located by the supplied trail collection as an acceptable detail and naturalness benchmark for mountain fronts and canyons. Preserve source-use and terrain rulings.',
         ['Boulder County mountain front and canyons','local GPX files are locators, not elevation data']),
        ('BOULDER-THROUGH-CANYONS',3,'Boulder County mountain-to-plain through-canyons',
         'Include several canyons cutting from the first mountain layer through the front and onto the plains, with the complete surrounding landform.',
         ['several mountain-to-front-plain canyon corridors','include floors, walls, ridges and mouths together'])]
    steps=[]
    for name,quote_index,place,decision,values in specifications:
        raw=registry.read_bytes();old=json.loads(raw)
        source_line=source.read_text(encoding='utf-8').splitlines().index('> '+quotes[quote_index])+1
        row=dict(obligation_id='OBL-20261129-'+name,source_id='AUTHOR-20261129-'+name,date='2026-11-29',
            sheets=['lp'],source_file=relative,source_line=source_line,place=place,decision=decision,
            values=values,author_verbatim=quotes[quote_index],status='CURRENT',
            status_reason='Explicit author correction; all specific terrain and source-use rulings survive.',
            amended_by=None,carrier='STANDING_RULE',carrier_evidence=relative,
            locator=dict(type='bbox',yxyx=[0,0,7572,8192],note='LP carver quality and benchmark scope, no geography or height change.'),
            named_artifacts=[relative],cited_in_governing=['AUTHOR-20261129-'+name],preserves_specific_terrain_rulings=True)
        if quote_index==1:row['supporting_author_verbatim']=[quotes[2],quotes[4]]
        current=json.loads(raw);current['obligations'].append(row);rows=current['obligations']
        current['meta']['counts']=dict(status=dict(collections.Counter(r['status'] for r in rows)),
            carrier=dict(collections.Counter(r['carrier'] for r in rows if r['carrier'])),
            with_machine_locator=sum(bool(r['locator']) for r in rows),
            current_by_sheet=dict(collections.Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets'])))
        registry.write_bytes((json.dumps(current,indent=1,ensure_ascii=False)+'\n').replace('\n','\r\n').encode())
        header=next(csv.reader(io.StringIO(csvraw.decode())));line=io.StringIO(newline='')
        csv.DictWriter(line,fieldnames=header,extrasaction='ignore').writerow(dict(row,sheets=' '.join(row['sheets']),values='; '.join(values),has_locator=True))
        csvraw+=line.getvalue().encode();flat.write_bytes(csvraw)
        steps.append(dict(previous_registry_sha256=hashlib.sha256(raw).hexdigest(),current_registry_sha256=file_identity(registry)['sha256'],
            prior_counts=old['meta']['counts'],prior_serialization=dict(indent=1,ensure_ascii=False,newline='\r\n',trailing_newline=True),
            row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
            obligation_id=row['obligation_id'],source_file=relative,source_line=source_line,
            author_verbatim=quotes[quote_index],source_identity=file_identity(source)))
    assert json.loads(registry.read_bytes())['obligations'][:-3]==json.loads(before)['obligations']
    with flat.open(encoding='utf-8',newline='') as f:csvrows=list(csv.DictReader(f))
    assert len(csvrows)==438
    assert [r['author_verbatim'] for r in csvrows[-3:]]==[quotes[i] for i in (0,1,3)]
    append=folder/'records/BOULDER_REGISTRY_APPEND_2026-11-29.json'
    write_new_json(append,dict(schema='exact-process-registry-append-chain-v1',steps=steps,
        purpose='Exact rejection and benchmark decisions; no terrain acceptance or source permission expansion.'))
    rejects=a.root/'ChatGPT/world_model/profiles/worlds/cearoi/rejected_terrain_v1.json'
    data=json.loads(rejects.read_bytes())
    for round_name,job,file in [('cd106','target_r2','CANYON-TARGET.npz'),('cd106','target_r3','CANYON-TARGET.npz'),
                               ('ad107','build_r1','ALPINE-DETAIL-TARGET.npz'),('ad107','build_r2','ALPINE-DETAIL-TARGET.npz')]:
        payload=Path('F:/LP-terrain/ChatGPT/world_model/evidence')/round_name/job/'out'/file
        report=payload.parent/('CANYON-TARGET.json' if round_name=='cd106' else 'TARGET.json')
        data['experiments'].append(dict(run_id=round_name+'/'+job,source_path_pair=[round_name,job],
            decision='author_rejected',author_rejection=True,obligation_id='OBL-20261129-DETAIL-TARGET-REJECTION',
            reason=quotes[0],assets=[dict(path=str(payload),**file_identity(payload))],
            diagnosis=dict(path=str(report),**file_identity(report))))
    rejects.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    (a.out/'REGISTRY-BEFORE.json').write_bytes(before)
    write_new_json(a.out/'AUTHORITY.json',dict(registry=file_identity(registry),rows=438,
        all_prior_435_rows_preserved=True,source=dict(path=str(source),**file_identity(source)),
        append_record=dict(path=str(append),**file_identity(append)),
        rejected_assets=4,rejection_inventory=file_identity(rejects),author_quotes=quotes,
        production_expansion_held=True,three_family_F3_review_still_owed=True))
    print('438 rows; prior 435 preserved; four rejected assets blocked; Boulder target recorded.')


if __name__=='__main__':dispatch(main)
