"""Register the LP build instruction and local channel method, retaining the prior rulings."""
import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PREVIOUS = HERE.parent/'ra27'
REG = ROOT/'ChatGPT/world_model/obligations/REGISTRY.json'
sys.path.insert(0,str(ROOT/'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def save(path,value):
    data=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode()
    if path.exists() and path.read_bytes()!=data:
        raise ValueError(f'Existing record differs: {path}')
    if not path.exists():
        path.write_bytes(data)

def run(out):
    rule=HERE/'RULING.md'
    ref=rule.relative_to(ROOT).as_posix()
    words='Proceed with the full 50 m LP terrain build. Derive the remaining channel levels in 24/74 from the river grades and fixed sea level, and surface any terrain decisions you need from me.'
    line=rule.read_text(encoding='utf-8').splitlines().index('> '+words)+1
    base=dict(source_id='D-116',date='2026-11-27',sheets=['lp'],source_file=ref,source_line=line,author_verbatim=words,
              status='CURRENT',amended_by=None,carrier='STANDING_RULE',named_artifacts=[ref],
              status_reason='Adds construction direction under existing terrain and water controls.',
              cited_in_governing=['R12-2','D-112','D-115','D-116'])
    rows=[dict(base,obligation_id='OBL-D116-LP-FULL-BUILD',place='Entire Lishan and Palantine terrain build, including its islands',
               decision='Proceed with the full 50 m LP terrain build and surface remaining author decisions. Specific resolutions for shelf and deep sea and existing project resource limits carry forward.',
               values=['50 m nominal land spacing'],locator=dict(type='bbox',yxyx=[0,0,7572,8192]),
               carrier_evidence='Whole LP dry-land inventory and native production window index in evidence/wh27.'),
          dict(base,obligation_id='OBL-D116-LP-24-74-CHANNEL-STAGES',place='LP-E025, reviewed block 24/74 and its receiving channel levels',
               decision='Derive the remaining channel water levels from the river grades and fixed sea level. Preserve connected freshwater and marine endpoints, the R12-2 lake stage and the accepted land footprint.',
               values=['Marine water stage exactly 0 m', '24/74'],locator=dict(type='bbox',yxyx=[2304,7104,2400,7200]),
               carrier_evidence='Native water contacts in evidence/hc27, source ring in evidence/lk28, connected water grades in evidence/cg27.')]
    storage_words=r'Use F:\LP-terrain, up to 1 TB. Keep final terrain and water tiles, drainage controls and restart data; regenerate temporary work when needed.'
    storage_line=rule.read_text(encoding='utf-8').splitlines().index('> '+storage_words)+1
    storage=dict(base,obligation_id='OBL-D117-LP-PRODUCTION-STORE',source_id='D-117',source_line=storage_line,
                 author_verbatim=storage_words,place='Retained outputs of the full LP production run',
                 decision='Use the designated F volume under its 1 TB ceiling. Persist terrain and water tiles, drainage controls and restart data and regenerate temporary work.',
                 values=[r'F:\LP-terrain','Maximum 1,000,000,000,000 bytes'],locator=dict(type='bbox',yxyx=[0,0,7572,8192]),
                 cited_in_governing=['D-116','D-117'],carrier_evidence='Checked production retention policy in evidence/rg28/EXTERNAL_RETENTION.json.')
    rows.append(storage)
    policy=dict(schema='lp-production-retention-v1',authority='D-117',author_words=storage_words,destination=r'F:\LP-terrain',
                cap_bytes=10**12,min_free_bytes=64*1024**3,audit_interval_bytes=50*10**9,
                retain=['terrain','water','drainage_controls','restart'],temporary='regenerate',local_evidence_budget='separate')
    policy_path=HERE/'EXTERNAL_RETENTION.json'
    save(policy_path,policy)
    reg=read(REG)
    old=read(PREVIOUS/'BINDING_INPUTS.json')
    known={r['obligation_id']:r for r in reg['obligations']}
    if all(r['obligation_id'] not in known for r in rows):
        assert digest(REG)==old['registry_sha256']
        assert known['OBL-D115-LEVEL-PLAIN-BLOCK-ACCEPTANCE']['status']=='CURRENT'
        reg['obligations'].extend(rows)
        write_registry(reg)
    else:
        assert all(known[r['obligation_id']]==r for r in rows)
    fresh={r['obligation_id']:r for r in read(REG)['obligations']}
    with REG.with_suffix('.csv').open(encoding='utf-8',newline='') as stream:
        table={r['obligation_id']:r for r in csv.DictReader(stream)}
    assert set(fresh)==set(table)
    for row in rows:
        ident=row['obligation_id']
        record=table[ident]
        assert fresh[ident]==row and record['decision']==row['decision']
        assert record['source_file']==ref and rule.read_text(encoding='utf-8').splitlines()[int(record['source_line'])-1]=='> '+row['author_verbatim']
    prior_carry=PREVIOUS/'CARRY_OVER_LP.json'
    carried=read(prior_carry)
    carry=HERE/'CARRY_OVER_LP.json'
    save(carry,dict(carried,registry_sha256=digest(REG),prior_inventory_sha256=digest(prior_carry),
                    prior_rows_retained=len(carried['rows'])))
    manifest=dict(old,registry_sha256=digest(REG),prior_manifest_sha256=digest(PREVIOUS/'BINDING_INPUTS.json'),
                  files={**old['files'],ref:digest(rule),carry.relative_to(ROOT).as_posix():digest(carry),policy_path.relative_to(ROOT).as_posix():digest(policy_path)},full_lp_construction={'decision':'D-116','user_words':words,'retention_obligation':storage['obligation_id'],
                     'whole_sheet_obligation':rows[0]['obligation_id'],'local_obligation':rows[1]['obligation_id']})
    save(HERE/'BINDING_INPUTS.json',manifest)
    declaration=read(PREVIOUS/'OBLIGATIONS_READBACK.json')
    declaration.update(binding_inputs_sha256=digest(HERE/'BINDING_INPUTS.json'),
        scope='Carry the D-116 construction and channel method in addition to all prior LP inputs. Geographic workers can narrow this sheet extent to their input domains.')
    save(HERE/'OBLIGATIONS_READBACK.json',declaration)
    out.mkdir(parents=True,exist_ok=True)
    save(out/'CHECK.json',dict(status='PASS',registry_rows=len(fresh),registry_sha256=digest(REG),csv_sha256=digest(REG.with_suffix('.csv')),
                               ids=[r['obligation_id'] for r in rows],old_rows_preserved=all(fresh[k]==r for k,r in known.items()),author_words=words))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args()
    run(args.out)
