"""Check the restored source, unchanged prior obligations and real legacy fjord lineage."""
from collections import Counter
import csv
import hashlib
import io
import os
from pathlib import Path
import sys
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.obligations.epoch import bridge,LEGACY,IDENTIFIER,permits_fjord_checkpoint
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity,load_json
from world_model.evidence_retention import retained_json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    reg=declared.record()['registry_sha256'];record=bridge();assert record['current_registry_sha256']==reg
    store=Path(load_json(POLICY)['destination'])
    doc=load_json(ROOT/'ChatGPT/world_model/obligations/REGISTRY.json');rows=doc['obligations']
    expected=dict(status=dict(Counter(r['status'] for r in rows)),carrier=dict(Counter(r['carrier'] for r in rows if r['carrier'])),
        with_machine_locator=sum(bool(r['locator']) for r in rows),current_by_sheet=dict(Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets'])))
    assert doc['meta']['counts']==expected and len(rows)==430
    prior=store/record['prior_registry']['file']
    old_csv=(prior.with_name('REGISTRY-before.csv')).read_bytes()
    new_csv=(ROOT/'ChatGPT/world_model/obligations/REGISTRY.csv').read_bytes()
    assert new_csv.startswith(old_csv)
    assert len(list(csv.DictReader(io.StringIO(new_csv.decode()))))==430
    for key in ('prior_registry','current_registry'):
        assert file_identity(store/record[key]['file'])==record[key]['identity']
    input_meta=load_json(HERE/'BINDING_INPUTS.json')
    assert input_meta['registry_sha256']==reg
    for name,digest in input_meta['files'].items():
        assert file_identity(ROOT/name)['sha256']==digest,name
    accepts=[r['obligation_id'] for r in retained_json(HERE/'OBLIGATIONS_before.json')['accept']]
    checker=Registry(os.environ['CEAROI_ROOT'],registry_path=str(prior))
    before=checker.check(dict(bbox=[1536,2400,1632,2496]),accepts)
    checker.rows=rows
    after=checker.check(dict(bbox=[1536,2400,1632,2496]),accepts)
    added=[r for r in after['hits'] if r['obligation_id']==IDENTIFIER]
    assert len(added)==1 and added[0]['flag']=='rule'
    assert [r for r in after['hits'] if r['obligation_id']!=IDENTIFIER]==before['hits']
    assert before['blocking']==after['blocking']
    assert before['untested_without_locator']==after['untested_without_locator']
    sys.path.insert(0,str(HERE/'fjord'))
    import eligible
    import batches
    selected=eligible.install()
    import regional
    runtime=eligible.runtime_sources(('batches','build','regional'))
    note,queue=batches.verified_installation(store,reg)
    assert note['registry']==queue['registry'] and permits_fjord_checkpoint(note['registry'],reg) and note['plots']>=831
    groups=batches.committed_indices(store,reg)
    assert len(groups)>=40 and all(permits_fjord_checkpoint(g['registry'],reg) for g in groups)
    active,held,index=regional.completed(reg)
    assert len(active)>=note['plots'] and index==note['queue']
    blocked=eligible.withheld()
    assert blocked and not any(r['terrain'] in blocked for r in active.values())
    assert permits_fjord_checkpoint(LEGACY,reg)
    assert not permits_fjord_checkpoint(reg,LEGACY) and not permits_fjord_checkpoint(LEGACY,'unrelated')
    write(args.out/'VERIFIED.json',dict(status='PASS',registry=reg,prior_registry=LEGACY,restored=IDENTIFIER,
        rows=430,unchanged_prior_rows=429,unchanged_prior_hits=len(before['hits']),exact_new_rule_hits=1,
        existing_fjord_squares=note['plots'],eligible_lineage_products=len(active),legacy_groups=len(groups),
        runtime_adapter_sources=runtime,preserved_quality_exclusions=sorted(blocked),
        binding_inputs_sha256=file_identity(HERE/'BINDING_INPUTS.json')['sha256'],terrain_bytes_changed=False))
if __name__=='__main__':dispatch(main)
