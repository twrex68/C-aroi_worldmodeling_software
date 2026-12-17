"""One-way provenance bridges for exact, documented registry additions."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from world_model.lp_production_store import checked_path
from world_model.safe_io import file_identity,load_json
LEGACY='2c85fc83f635f2602fe44d0b21826661360014f47afedd576e98c36d1461d20e'
RESTORED='020bb2b3cb9724a36bd446cc3c8aa2909b15f395396c996eb18ff9907da2c387'
REFERENCE_POLICY='c1ba885b99ee2f69b4030e93a54c67d9f7ddd62bbd8c211fc6a46f5dbe783698'
RECOVERY_CHAIN_SHA256='d24d516b293d78468aace0b7b71ef4fe8c0804951658e7fba1990874f8d30de0'
COUPLED_APPEND_SHA256='6ab04d7280db90fc346b35d6cf8b3dbbc2f138715f05b9ed286372810cea5da5'
BOULDER_APPEND_SHA256='ff2ac59feb10195420015d9f93437c1b0f154f0c9e00dbcb67bbe9dfa6bc861b'
ACTUAL_TERRAIN_APPEND_SHA256='4e108d693797efc6decac27666874ff6c870f1aabd10e17a8e841fee55feb2b5'
PROCESS_FORMATION_APPEND_SHA256='6d676634820428381179b7736f4a7c69d7213bf37eac573bff56c37bfde4e99a'
LANDLAB_INSTALL_APPEND_SHA256='94798b86c3e7e6a4453dc154522b0017be42b20486740a4c1a233b0311866f1f'
F3_RECOVERY_ARCHITECTURE_APPEND_SHA256='b3fd1a0b2c7ebb812c912abd4dc8e664de520306657f6006f7767a351843942e'
THREE_FAMILY_IMPLEMENTATION_APPEND_SHA256='bdff072bc27673a67245d889dde73ab0f1fe64005b2ebc42984606a88d42afac'
FULL_TERRAIN_AUDIT_APPEND_SHA256='2836de44b336ebe06a54511fd9eb5ed59dc198619c4f3e18ce6e791a77b510c6'
AUDIT_CONTINUATION_APPEND_SHA256='1a74174825929bddd33da48c39f7bfb8d5d8d5fefa9da8c57cd980972191eeb0'
POLICY_IDENTIFIER='OBL-20261129-CARVER-READINESS-REFERENCE-POLICY'
POLICY_QUOTE='Adopt the revised plan, update the qualification requirements, and resume work on the LP carvers. Keep the approved F3 quality and all my terrain rulings, and collect further references where testing shows a need.'
POLICY_SOURCE='ChatGPT/world_model/obligations/records/CARVER_READINESS_POLICY_2026-11-29.md'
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

def qualify_reference_policy_append(previous,current):
    """Only the adopted process rule may be added; all geography stays exact."""
    if current['obligations'][:-1]!=previous['obligations']:
        raise ValueError('A pre-existing obligation changed')
    if {k:v for k,v in current['meta'].items() if k!='counts'}!={k:v for k,v in previous['meta'].items() if k!='counts'}:
        raise ValueError('Unrelated registry metadata changed')
    row=current['obligations'][-1]
    expected=dict(obligation_id=POLICY_IDENTIFIER,source_id='AUTHOR-20261129-CARVER-READINESS',
        date='2026-11-29',sheets=['world','lp'],source_file=POLICY_SOURCE,source_line=3,
        author_verbatim=POLICY_QUOTE,status='CURRENT',carrier='STANDING_RULE',
        preserves_specific_terrain_rulings=True)
    if any(row.get(k)!=v for k,v in expected.items()):
        raise ValueError('This is not the exact adopted reference policy')
    if row['locator'].get('type')!='bbox' or row['locator'].get('yxyx')!=[0,0,7572,8192]:
        raise ValueError('Unexpected reference-policy footprint')
    if any(r['obligation_id']==POLICY_IDENTIFIER for r in previous['obligations']):
        raise ValueError('The reference policy already existed')
    return row

def reference_policy_predecessor(raw,record):
    """Recover and hash the exact pre-policy bytes, without altering old records."""
    if (record['previous_registry_sha256']!=RESTORED or
        record['current_registry_sha256']!=REFERENCE_POLICY or
        hashlib.sha256(raw).hexdigest()!=REFERENCE_POLICY):
        raise ValueError('Unknown reference-policy registry transition')
    current=json.loads(raw)
    previous=json.loads(raw)
    previous['obligations'].pop()
    previous['meta']['counts']=record['prior_counts']
    qualify_reference_policy_append(previous,current)
    fmt=record['prior_serialization']
    recovered=(json.dumps(previous,indent=fmt['indent'],ensure_ascii=fmt['ensure_ascii'])+
        ('\n' if fmt['trailing_newline'] else '')).replace('\n',fmt['newline']).encode('utf-8')
    if hashlib.sha256(recovered).hexdigest()!=RESTORED:
        raise ValueError('Prior terrain registry bytes changed')
    return previous

def recovery_steps():
    """Read pinned immutable append records; never rewrite an older record."""
    steps=[]
    for name,digest in (
        ('RECOVERY_REGISTRY_APPEND_CHAIN_2026-11-29.json',RECOVERY_CHAIN_SHA256),
        ('COUPLED_REGISTRY_APPEND_2026-11-29.json',COUPLED_APPEND_SHA256),
        ('BOULDER_REGISTRY_APPEND_2026-11-29.json',BOULDER_APPEND_SHA256),
        ('ACTUAL_TERRAIN_REGISTRY_APPEND_2026-11-29.json',ACTUAL_TERRAIN_APPEND_SHA256),
        ('PROCESS_FORMATION_REGISTRY_APPEND_2026-11-29.json',PROCESS_FORMATION_APPEND_SHA256),
        ('LANDLAB_INSTALL_REGISTRY_APPEND_2026-11-29.json',LANDLAB_INSTALL_APPEND_SHA256),
        ('F3_RECOVERY_ARCHITECTURE_REGISTRY_APPEND_2026-11-29.json',F3_RECOVERY_ARCHITECTURE_APPEND_SHA256),
        ('THREE_FAMILY_IMPLEMENTATION_REGISTRY_APPEND_2026-11-30.json',THREE_FAMILY_IMPLEMENTATION_APPEND_SHA256),
        ('CEAROI_PHYS_LOG_audit-registry-append_v1.json',FULL_TERRAIN_AUDIT_APPEND_SHA256),
        ('AUDIT_CONTINUATION_REGISTRY_APPEND_2026-11-30.json',AUDIT_CONTINUATION_APPEND_SHA256),
        ('LP_BUILD_REGISTRY_APPEND_2026-12-04.json','8ef018ec35032e5151ef39204287b2f68138616fa8bdbe62e054869a0ddc5dbc'),
        ('LP_PILOT_ACCOUNTING_APPEND_2026-12-04.json','aae32c26a2695ad1c87063e716b6bb63bdd59a689b691f69d0fe0b75560e5437'),
        ('LP_DECEMBER_REVIEW_APPEND_2026-12-12.json','5f75d9779d965c1a194dee571e7dd83cc40e3a0c82d37166e9926257a3025a92')):
        path=HERE/'records'/name
        if file_identity(path)['sha256']!=digest:
            raise ValueError('Recovery append record changed')
        steps.extend(load_json(path)['steps'])
    return steps

def _restore_group(current, step, root):
    """Undo an atomic append without inventing intermediate registry epochs."""
    for entry in reversed(step['rows']):
        row = current['obligations'].pop()
        digest = hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        fields = ('obligation_id', 'source_file', 'source_line', 'author_verbatim')
        if digest != entry['row_sha256'] or any(row[k] != entry[k] for k in fields):
            raise ValueError('Recovery decision changed')
        source = root / entry['source_file']
        if file_identity(source) != entry['source_identity']:
            raise ValueError('Recovery author source changed')
        line = source.read_text(encoding='utf-8').splitlines()[entry['source_line'] - 1]
        if not entry['author_verbatim'] or entry['author_verbatim'] not in line:
            raise ValueError('Recovery author quote missing')
    current['meta']['counts'] = step['prior_counts']
    # December used compact LF rows after a CRLF registry. Preserve that
    # exact ending and check it against the remaining rows and prior hash.
    count = step['prior_compact_rows']
    if count:
        kept = current['obligations'][-count:]
        del current['obligations'][-count:]
    raw = (json.dumps(current, indent=1, ensure_ascii=False) + '\n').replace('\n', '\r\n').encode()
    if count:
        raw = raw.removesuffix(b'\r\n ]\r\n}\r\n') + step['prior_suffix'].encode()
        if json.loads(raw)['obligations'][-count:] != kept:
            raise ValueError('Prior compact rows changed')
    if hashlib.sha256(raw).hexdigest() != step['previous_registry_sha256']:
        raise ValueError('Prior terrain registry bytes changed')
    return raw


def geography_transition():
    path = HERE/'records/LP_GEOGRAPHY_TRANSITION_2026-12-16.json'
    if file_identity(path)['sha256'] != 'f0dbf4e6935c631407544d287e4c19e0fd455c03c0eb02a1e99d3ee2bc1efcb1':
        raise ValueError('LP geography transition changed')
    return load_json(path)


def geography_predecessor(raw, root=ROOT):
    """Authenticate the mixed amendment and append without reserializing historical rows."""
    step = geography_transition()
    if hashlib.sha256(raw).hexdigest() != step['current_registry_sha256']:
        raise ValueError('Unknown recovery registry epoch')
    for name, identity in step['sources'].items():
        if file_identity(root/name) != identity:
            raise ValueError('LP geography source changed')
    lines = raw.decode().splitlines(keepends=True)
    for start, stop, original in reversed(step['reverse_lines']):
        lines[start:stop] = original
    prior = ''.join(lines).encode()
    if hashlib.sha256(prior).hexdigest() != step['previous_registry_sha256']:
        raise ValueError('LP geography predecessor changed')
    return prior


def recovery_predecessor(raw, steps=None, root=None):
    """Peel only the pinned recovery process additions, preserving exact bytes.

    This establishes provenance compatibility, never approval of a surface.
    Each complete new row and source is bound, not just its identifier.
    """
    root=ROOT if root is None else Path(root)
    if steps is None:
        steps=recovery_steps()
    live=hashlib.sha256(raw).hexdigest()
    transition = geography_transition()
    if live == transition['current_registry_sha256']:
        prior = geography_predecessor(raw, root)
        recovered, history = recovery_predecessor(prior, steps, root)
        return recovered, history + [live]
    epochs=[REFERENCE_POLICY]+[step['current_registry_sha256'] for step in steps]
    if live not in epochs:
        raise ValueError('Unknown recovery registry epoch')
    stop=epochs.index(live)
    for index in range(stop-1,-1,-1):
        step=steps[index]
        if step['previous_registry_sha256']!=epochs[index]:
            raise ValueError('Broken recovery append chain')
        current=json.loads(raw)
        if 'rows' in step:
            raw=_restore_group(current,step,root)
            continue
        row=current['obligations'][-1]
        digest=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        if digest!=step['row_sha256'] or row['obligation_id']!=step['obligation_id']:
            raise ValueError('Recovery decision changed')
        source=root/step['source_file']
        text=source.read_text(encoding='utf-8')
        mode=step.get('source_mode')
        if mode=='whole_file':
            quoted=text
            expected=step['author_verbatim']
        elif mode is None:
            quoted=text.splitlines()[step['source_line']-1]
            expected='> '+step['author_verbatim']
        elif mode in ('plain_line','answer_line'):
            quoted=text.splitlines()[step['source_line']-1]
            expected=('Author answer: ' if mode=='answer_line' else '')+step['author_verbatim']
        else:
            raise ValueError('Unknown recovery author source mode')
        if (file_identity(source)!=step['source_identity'] or
            quoted!=expected):
            raise ValueError('Recovery author source changed')
        current['obligations'].pop()
        current['meta']['counts']=step['prior_counts']
        fmt=step['prior_serialization']
        raw=(json.dumps(current,indent=fmt['indent'],ensure_ascii=fmt['ensure_ascii'])+
            ('\n' if fmt['trailing_newline'] else '')).replace('\n',fmt['newline']).encode()
        if hashlib.sha256(raw).hexdigest()!=step['previous_registry_sha256']:
            raise ValueError('Prior terrain registry bytes changed')
    return raw, epochs[:stop+1]

@lru_cache(maxsize=1)
def bridge():
    record=load_json(ROUND/'EPOCH_BRIDGE.json')
    if record['previous_registry_sha256']!=LEGACY:
        raise ValueError('Unknown predecessor registry')
    raw=(HERE/'REGISTRY.json').read_bytes()
    live=hashlib.sha256(raw).hexdigest()
    compatible=[LEGACY,RESTORED]
    if live not in (LEGACY,RESTORED,REFERENCE_POLICY):
        raw,recovery_epochs=recovery_predecessor(raw)
        compatible+=recovery_epochs
    current=json.loads(raw)
    if hashlib.sha256(raw).hexdigest()==REFERENCE_POLICY:
        if REFERENCE_POLICY not in compatible:compatible.append(REFERENCE_POLICY)
        policy_record=load_json(HERE/'records/CARVER_READINESS_REGISTRY_APPEND_2026-11-29.json')
        current=reference_policy_predecessor(raw,policy_record)
        source=ROOT/POLICY_SOURCE
        if (policy_record['author_verbatim']!=POLICY_QUOTE or
            file_identity(source)!=policy_record['author_source']['identity'] or
            source.read_text(encoding='utf-8').splitlines()[2]!='> '+POLICY_QUOTE):
            raise ValueError('Adopted reference-policy author source changed')
    elif live!=record['current_registry_sha256']:
        raise ValueError('The bridge does not describe the live registry')
    policy=load_json(HERE.parent/'evidence/rg28/EXTERNAL_RETENTION.json')
    previous=checked_path(Path(policy['destination']),record['prior_registry']['file'])
    if file_identity(previous)!=record['prior_registry']['identity']:
        raise ValueError('Archived registry changed')
    if record['prior_registry']['identity']['sha256']!=LEGACY:
        raise ValueError('Wrong archived registry')
    qualify_restoration(load_json(previous),current)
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
    return dict(record,current_registry_sha256=live,
        compatible_epochs=compatible)

def permits_fjord_checkpoint(previous,current):
    if previous==current:
        return True
    record=bridge()
    epochs=record.get('compatible_epochs',[LEGACY,record['current_registry_sha256']])
    # The December geography amendment changes routing. Proven ancestry
    # does not qualify a pre-amendment checkpoint against new controls.
    if current == geography_transition()['current_registry_sha256']:
        return False
    return previous in epochs and current in epochs and epochs.index(previous)<epochs.index(current)

def require_fjord_epoch(current):
    if current!=LEGACY:
        record=bridge()
        if current not in record.get('compatible_epochs',[LEGACY,record['current_registry_sha256']]):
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
