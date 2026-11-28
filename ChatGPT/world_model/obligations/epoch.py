"""One-way provenance bridge for the restored, already-authored R151 bed-rise rule."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from world_model.lp_production_store import checked_path
from world_model.safe_io import file_identity,load_json
LEGACY='2c85fc83f635f2602fe44d0b21826661360014f47afedd576e98c36d1461d20e'
IDENTIFIER='OBL-R151-base-rise'
QUOTE='yes that was the rule, the original cores and ridges rise with raised beds and then are carved by erosion/glaciation/etc.'
HERE=Path(__file__).resolve().parent
ROUND=HERE.parent/'evidence/rr46'
ROOT=HERE.parents[2]

def qualify_restoration(previous,current):
    if current['obligations'][:-1]!=previous['obligations']:
        raise ValueError('A pre-existing obligation changed')
    if {k:v for k,v in current['meta'].items() if k!='counts'}!={k:v for k,v in previous['meta'].items() if k!='counts'}:
        raise ValueError('Unrelated registry metadata changed')
    row=current['obligations'][-1]
    expected=dict(obligation_id=IDENTIFIER,source_id='R151',date='2026-10-29',sheets=['lp'],
        source_file='AUTHOR_RULINGS_2026-10-28_R151.md',source_line=25,author_verbatim=QUOTE,
        status='CURRENT',carrier='STANDING_RULE')
    if any(row.get(k)!=v for k,v in expected.items()):
        raise ValueError('This is not the exact R151 restoration')
    if row['locator'].get('type')!='bbox' or row['locator'].get('yxyx')!=[0,0,7572,8192]:
        raise ValueError('Unexpected restored-rule footprint')
    if any(r['obligation_id']==IDENTIFIER for r in previous['obligations']):
        raise ValueError('The restored rule already existed')
    return row

@lru_cache(maxsize=1)
def bridge():
    record=load_json(ROUND/'EPOCH_BRIDGE.json')
    if record['previous_registry_sha256']!=LEGACY:
        raise ValueError('Unknown predecessor registry')
    raw=(HERE/'REGISTRY.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=record['current_registry_sha256']:
        raise ValueError('The bridge does not describe the live registry')
    policy=load_json(HERE.parent/'evidence/rg28/EXTERNAL_RETENTION.json')
    previous=checked_path(Path(policy['destination']),record['prior_registry']['file'])
    if file_identity(previous)!=record['prior_registry']['identity']:
        raise ValueError('Archived registry changed')
    if record['prior_registry']['identity']['sha256']!=LEGACY:
        raise ValueError('Wrong archived registry')
    qualify_restoration(load_json(previous),json.loads(raw))
    source=ROOT/'AUTHOR_RULINGS_2026-10-28_R151.md'
    if file_identity(source)!=record['author_source']:
        raise ValueError('Author source changed')
    if source.read_text(encoding='utf-8').splitlines()[24]!='> '+QUOTE:
        raise ValueError('Restored author quote changed')
    prior=ROOT/record['prior_binding']['file']
    if file_identity(prior)!=record['prior_binding']['identity']:
        raise ValueError('Prior binding changed')
    if load_json(prior)['files']['AUTHOR_RULINGS_2026-10-28_R151.md']!=record['author_source']['sha256']:
        raise ValueError('The rule was not in the bound predecessor author source')
    return record

def permits_fjord_checkpoint(previous,current):
    if previous==current:
        return True
    if previous!=LEGACY:
        return False
    record=bridge()
    return current==record['current_registry_sha256']

def require_fjord_epoch(current):
    if current!=LEGACY and current!=bridge()['current_registry_sha256']:
        raise ValueError('Unsupported active registry epoch')

def fjord_catalogue_key(xml,qualified,deferred,registry):
    payload=b'checked-batch-v1'+xml+qualified.encode()+str(deferred).encode('utf-8')
    if registry!=LEGACY:
        payload+=b'\nregistry='+registry.encode()
    return hashlib.sha256(payload).hexdigest()[:12]

def fjord_product_tag(identity,producer,registry,source,predecessor=None):
    return hashlib.sha256(json.dumps(dict(identity=identity,producer=producer,registry=registry,
        source=source,predecessor=predecessor),sort_keys=True).encode()).hexdigest()[:20]

def validate_batch_epoch(batch,manifest_registry):
    if batch.get('registry')!=manifest_registry or any(row.get('registry')!=manifest_registry for row in batch['products']):
        raise ValueError('Batch origins disagree with their immutable manifest')

def supports_local_wave(wave,current):
    if not permits_fjord_checkpoint(wave.get('registry'),current):
        return False
    validate_batch_epoch(wave,wave['registry'])
    return True

def validate_installation_epoch(note,queue,manifest_registry):
    if note.get('registry')!=manifest_registry or queue.get('registry')!=manifest_registry:
        raise ValueError('Installation header disagrees with its immutable manifest')
    if any(not permits_fjord_checkpoint(row.get('registry'),manifest_registry) for row in queue['completed']):
        raise ValueError('Unsupported origin in installed queue')
