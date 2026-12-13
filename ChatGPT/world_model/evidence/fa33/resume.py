"""Recover the real grouped F release with an older catalogue and an empty local worker history."""
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from batches import committed_indices,save_group,durable_groups
from sites import HERE,STORE,dispatch,save
from lineage import active_products
import regional

def run(a):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    reg=declared.record()['registry_sha256']
    before=load_json(HERE/'check_r4/out/CHECK.json')
    earlier=load_json(STORE/before['release'])
    q=before['queue']
    assert file_identity(STORE/q)==earlier['files'][q]
    old=load_json(STORE/q);groups=committed_indices(STORE,reg)
    if not groups:raise ValueError('Await first real grouped release')
    real=[r for group in groups for r in group['products']]
    heads=active_products(old['completed']+real)
    with tempfile.TemporaryDirectory(dir=a.work) as scratch:
        s=Path(scratch)
        # Simulate a loss after manifest commit and before the local receipts
        # or latest regional VRT are available. Products are checked against
        # real external files; only the catalogue choice and local history change.
        with patch.object(regional,'verified_installation',return_value=(before,old)),patch.dict(os.environ,{'CEAROI_FJORD_ROUND':str(s)}):
            recovered,held,_=regional.completed(reg)
        keys=set(recovered);old_keys={tuple(r['tile']) for r in old['completed']}
        new_keys={tuple(r['tile']) for r in real}
        assert keys==old_keys|new_keys
        for r in real:
            actual=recovered[tuple(r['tile'])]
            assert actual['identity']==heads[tuple(r['tile'])]['identity']
            assert file_identity(STORE/r['terrain'])==r['identity']
            manifest=load_json(STORE/r['release'])
            assert file_identity(STORE/r['ownership'])==manifest['files'][r['ownership']]
        recovered_twice=active_products(list(recovered.values())+old['completed']+durable_groups(STORE,reg))
        assert {k:v['terrain'] for k,v in recovered_twice.items()}=={k:v['terrain'] for k,v in recovered.items()}
        assert len(recovered_twice)==len(recovered)
        queue=load_json(HERE/'sites_r2/out/SITES.json')['queue']
        next_keys=[tuple(r['tile']) for r in queue if tuple(r['tile']) not in recovered and tuple(r['tile']) not in held]
        assert not set(next_keys)&new_keys and len(next_keys)==len(set(next_keys))
        # Simulate the other interruption boundary with actual bytes. The first
        # numerical payload exists but the manifest was never committed.
        fake=s/'s';fake.mkdir();work=s/'w';work.mkdir()
        payload={};records=[]
        for i in range(2):
            f=work/str(i);f.write_bytes(bytes((i,117)));ident=file_identity(f)
            name=f'terrain/t/{i}';payload[name]=(f,ident);records.append(dict(tile=[9,i],identity=ident,terrain=name))
        first=fake/'terrain/t/0';first.parent.mkdir(parents=True);first.write_bytes((work/'0').read_bytes())
        assert not durable_groups(fake,'manufactured')
        stamp=first.stat().st_mtime_ns
        policy=dict(cap_bytes=10000000,min_free_bytes=0,audit_interval_bytes=10000000)
        once=save_group(fake,work,payload,records,'manufactured',policy)
        again=save_group(fake,work,payload,records,'manufactured',policy)
        assert once==again==durable_groups(fake,'manufactured') and first.stat().st_mtime_ns==stamp
        assert len(list((fake/'releases').glob('*.json')))==1
    save(a.out/'RESUME.json',dict(status='PASS',registry=reg,before=before['release'],prior_distinct=len(old_keys),
        grouped_receipts=len(groups),recovered_real_outputs=len(real),merged_distinct=len(keys),
        repeated_recovery_distinct=len(recovered_twice),next_unscreened_ordinary_slots=len(next_keys),
        rescheduled_any_recovered_tile=False,precommit_orphan_ignored=True,partial_payload_reused=True,
        manufactured_replay_manifest_count=1,source_hashes_verified=len(real)))
if __name__=='__main__':
    dispatch(run)
