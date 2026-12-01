"""Verify native ODS data preservation and create a compact native review copy."""
import csv
import hashlib
import importlib.util
import json
import subprocess
from decimal import Decimal
from pathlib import Path
from xml.parsers import expat
from zipfile import ZipFile
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

WIDTHS={'Assessment':7,'Scan totals':5,'Groups':7,'Approaches':4,
        'Code duplicates':6,'Gaps':3,'Files 1':8,'Files 2':8}


def content_digest(path):
    """Hash logical ordered cell values, ignoring styles and empty grid padding."""
    result={};state={'sheet':None,'row':None,'cell':None,'p':False}
    def start(name,attrs):
        if name=='table:table':
            sheet=attrs['table:name'];state['sheet']=sheet
            result[sheet]={'hash':hashlib.sha256(),'nonempty_rows':0}
        elif name=='table:table-row' and state['sheet']:
            state['row']=[];state['repeat']=int(attrs.get('table:number-rows-repeated','1'))
        elif name=='table:table-cell' and state['row'] is not None:
            state['cell']={'type':attrs.get('office:value-type'),'value':attrs.get('office:value'),
                'repeat':int(attrs.get('table:number-columns-repeated','1')),'text':[]}
        elif state['cell'] is not None:
            if name=='text:p':
                if state['cell']['text']:state['cell']['text'].append('\n')
                state['p']=True
            elif state['p'] and name=='text:s':state['cell']['text'].append(' '*int(attrs.get('text:c','1')))
            elif state['p'] and name=='text:tab':state['cell']['text'].append('\t')
            elif state['p'] and name=='text:line-break':state['cell']['text'].append('\n')
    def text(value):
        if state['p'] and state['cell'] is not None:state['cell']['text'].append(value)
    def end(name):
        if name=='text:p':state['p']=False
        elif name=='table:table-cell' and state['cell'] is not None:
            c=state['cell'];value=''.join(c['text'])
            if c['type']=='float':value=format(Decimal(c['value']).normalize(),'f')
            width=WIDTHS[state['sheet']]
            state['row'].extend([value]*min(c['repeat'],max(0,width-len(state['row']))))
            state['cell']=None
        elif name=='table:table-row' and state['row'] is not None:
            values=state['row'];sheet=state['sheet']
            if any(values):
                values+=['']*(WIDTHS[sheet]-len(values))
                raw=(json.dumps(values,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
                for _ in range(state['repeat']):result[sheet]['hash'].update(raw)
                result[sheet]['nonempty_rows']+=state['repeat']
            state['row']=None
        elif name=='table:table':state['sheet']=None
    parser=expat.ParserCreate();parser.StartElementHandler=start;parser.EndElementHandler=end;parser.CharacterDataHandler=text
    with ZipFile(path) as archive,archive.open('content.xml') as stream:
        for block in iter(lambda:stream.read(1048576),b''):parser.Parse(block,False)
        parser.Parse(b'',True)
    return {k:dict(rows=v['nonempty_rows'],sha256=v['hash'].hexdigest()) for k,v in result.items()}


def native(a,source,name,extension):
    out=a.out/name;out.mkdir()
    command=['C:/Program Files/LibreOffice/program/soffice.com',
        '-env:UserInstallation='+(a.work/name).as_uri(),'--headless','--convert-to',extension,'--outdir',str(out),str(source)]
    result=subprocess.run(command,capture_output=True,text=True,timeout=180)
    target=out/(source.stem+'.'+extension)
    record=dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,output_exists=target.is_file())
    assert result.returncode==0 and target.is_file(),record
    return target,record


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30'
    old=audit/'CEAROI_PHYS_LOG_final-inventory_v1.ods'
    full=a.out.parents[1]/'native_r1/out/full'/old.name
    original=content_digest(old);rewritten=content_digest(full)
    assert original==rewritten,'Native save changed logical spreadsheet content'
    assert sum(original[k]['rows']-1 for k in ('Files 1','Files 2'))==575735
    print('All eight sheets and 575735 file rows match native rewrite.',flush=True)
    builder=audit/'CEAROI_PHYS_LOG_final-assessment-builder_v1.py'
    spec=importlib.util.spec_from_file_location('audit_ods_builder',builder)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    scan_dir=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ar01c/scan_r1/out')
    scan=json.loads((scan_dir/'SCAN.json').read_bytes())
    groups=list(csv.reader((scan_dir/'GROUPS.csv').open(encoding='utf-8',newline='')))
    dup=json.loads((scan_dir/'SOURCE-DUPLICATES.json').read_bytes())
    tables=[('Assessment',['ID','Asset group','Disposition','Keep or incorporate','Reason and value','Limit or removal condition','Evidence'],module.FINDINGS),
        ('Scan totals',['Category','Decision','Files','Logical bytes','Reason'],
         [[r['category'],r['decision'],r['files'],r['bytes'],r['reason']] for r in scan['categories']]),
        ('Groups',groups[0],groups[1:]),
        ('Approaches',['Historical approach','Construction','Observed result or limit','Candidate disposition and retained value'],module.source_approaches(a.root)),
        ('Code duplicates',['SHA256','Copies','Bytes each','Redundant logical bytes','Example location','Disposition'],
         ((r['sha256'],r['copies'],r['bytes_each'],r['redundant_logical_bytes'],r['locations'][0]['root']+':'+r['locations'][0]['path'],r['disposition']) for r in dup)),
        ('Gaps',['Root','Path','Issue'],((r['root'],r['path'],r.get('error',r.get('reason'))) for r in scan['errors']+scan['exclusions']))]
    compact=a.out/'CEAROI_PHYS_LOG_review-index_v1.ods';module.ods(compact,tables)
    review,review_save=native(a,compact,'compact-native','ods')
    review_values=content_digest(review)
    assert review_values=={k:v for k,v in original.items() if not k.startswith('Files ')}
    _,full_reopen=native(a,full,'full-reopened','csv')
    _,review_reopen=native(a,review,'review-reopened','csv')
    (a.out/'REPAIR.json').write_text(json.dumps(dict(status='NATIVE_OPEN_AND_CONTENT_VERIFIED',
        original=original,rewritten=rewritten,all_original_values_preserved=True,file_inventory_rows=575735,
        compact_review_sheets=review_values,compact_omission='Only Files 1 and Files 2; all file records remain in the full inventory.',
        full_native_path=str(full),review_native_path=str(review),
        native_checks=dict(review_save=review_save,full_reopen=full_reopen,review_reopen=review_reopen),
        diagnosis='Original opened in isolated LibreOffice; exact user-facing failure was not reproduced. Its content.xml exceeds 500 MB. Native packaging and a compact review view address compatibility and practical opening cost, without claiming a proven single root cause.'),indent=2)+'\n',encoding='utf-8')
    print('Full and compact workbooks both reopened in native LibreOffice; all data reconciled.',flush=True)


if __name__=='__main__':dispatch(main)
