"""Commit a full regional wave as one immutable transaction and recover manifest-last receipts."""
import hashlib
import json
from pathlib import Path
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from world_model.obligations.epoch import permits_fjord_checkpoint,validate_batch_epoch,validate_installation_epoch

def save_group(store,work,payloads,records,registry,policy,deferred=()):
    if not records and not deferred:return []
    payloads=dict(payloads)
    # Identity includes every restart journal, mask and numeric tile. Replaying the
    # same work publishes the same manifest even after a process interruption.
    fingerprint=dict(identities={name:ident for name,(_,ident) in sorted(payloads.items())},
        deferred=sorted(deferred,key=lambda r:tuple(r['tile'])),registry=registry)
    digest=hashlib.sha256(json.dumps(fingerprint,sort_keys=True).encode()).hexdigest()[:20]
    group='northern-lp-fjords-v5-batch-'+digest
    relative='restart/fjords/v5/regional-batches/'+digest+'.json'
    name='releases/'+group+'.json'
    entries=[dict(**r,release=name) for r in records]
    doc=work/'batch-index.json'
    doc.write_text(json.dumps(dict(registry=registry,products=entries,deferred=list(deferred)),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    payloads[relative]=(doc,file_identity(doc))
    result=publish(store,group,payloads,dict(scope='Grouped 50 m marine forks and joins',registry=registry,
        products=len(entries),regional_index=relative),policy,work)
    assert result['manifest']==name
    return entries

def verified_installation(store,registry):
    verified=[]
    for doc in (store/'restart/fjords/v5').glob('northern-*/installation.json'):
        digest=doc.parent.name.split('-')[-1]
        pub=store/f'releases/northern-fjords-v5-{digest}.json'
        if not pub.is_file():continue
        release=load_json(pub);key=doc.relative_to(store).as_posix()
        if not permits_fjord_checkpoint(release['summary']['registry'],registry):continue
        if file_identity(doc)!=release['files'][key]:raise ValueError('Verified installation mismatch')
        note=load_json(doc)
        verified.append((note['plots'],len(note.get('sites',[])),pub.stat().st_mtime_ns,note,release))
    if not verified:return None,None
    _,_,_,note,release=max(verified,key=lambda q:q[:3])
    for key in (note['queue'],note['vrt']):
        if file_identity(store/key)!=release['files'][key]:raise ValueError('Installed GIS index mismatch')
    queue=load_json(store/note['queue'])
    validate_installation_epoch(note,queue,release['summary']['registry'])
    return note,queue

def committed_indices(store,registry):
    """Only a committed manifest makes an installed batch eligible for validation."""
    result=[]
    for path in sorted((store/'releases').glob('northern-lp-fjords-v5-batch-*.json')):
        meta=load_json(path)
        if not permits_fjord_checkpoint(meta['summary']['registry'],registry):continue
        index=meta['summary']['regional_index']
        if file_identity(store/index)!=meta['files'][index]:raise ValueError('Regional restart index mismatch')
        doc=load_json(store/index);rows=doc['products']
        validate_batch_epoch(doc,meta['summary']['registry'])
        if len(rows)!=meta['summary']['products']:raise ValueError('Regional restart count mismatch')
        for row in rows:
            if row['identity']!=meta['files'][row['terrain']]:raise ValueError('Numerical identity disagreement')
        result.append(doc)
    return result

def durable_groups(store,registry):
    return [r for block in committed_indices(store,registry) for r in block['products']]
