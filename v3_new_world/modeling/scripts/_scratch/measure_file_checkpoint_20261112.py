"""Actual full-size unchanged field publication, no terrain generation.

REUSE CHECK: FileCheckpointStore extends the existing durable journal; this
reopens the same retained support and tests its actual host readback path.
The 47.46 MB witness does not certify full multistage compression/runtime.
"""
from pathlib import Path
import argparse,hashlib,json,time,os
import numpy as np
from world_model.checkpoint_v2 import FileCheckpointStore
from world_model.safe_io import file_identity

R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
profile=B/'rss12/prepare_r1/out/PROFILE.json';p=json.loads(profile.read_text())
source=R/p['inputs']['support']['path'];assert file_identity(source)['sha256']==p['inputs']['support']['sha256']
with np.load(source,allow_pickle=False) as d:z=d['baseline_m']
started=time.perf_counter();store=FileCheckpointStore(a.out/'journal','d'*64,max_blob_bytes=64*1024**2,max_entries=1)
stage=store.root/'staging';stage.mkdir();path=stage/'unchanged_control_height.npy'
t=time.perf_counter()
with path.open('xb') as f:np.save(f,z,allow_pickle=False);f.flush();os.fsync(f.fileno())
write_seconds=time.perf_counter()-t
t=time.perf_counter();record=store.commit_file(path,dict(terrain_generated=False,source_sha256=p['inputs']['support']['sha256'],cells=z.size))
publication_seconds=time.perf_counter()-t
t=time.perf_counter();assert store.recover()==[record]
saved=np.load(store.root/record['blob']['path'],allow_pickle=False,mmap_mode='r')
assert saved.shape==z.shape and saved.dtype==z.dtype
for start in range(0,z.shape[0],64):assert np.array_equal(saved[start:start+64],z[start:start+64])
assert not path.exists();assert file_identity(source)['sha256']==p['inputs']['support']['sha256']
readback_seconds=time.perf_counter()-t
# Retained component fields give an exact uncompressed storage model for the
# same array schema at full size. Compression ratios and runtime do not scale
# by this calculation and remain unclaimed.
prior=B/'dcr12/candidate_r6/out/journal/commit-000001.json';old=json.loads(prior.read_text())
payload=prior.parent/old['blob']['path'];assert file_identity(payload)=={k:old['blob'][k] for k in ('bytes','sha256')}
fields=[]
with np.load(payload,allow_pickle=False) as d:
    for name in d.files:
        field=d[name];assert field.shape==(256,256) and field.dtype.kind in 'bfiu'
        fields.append(dict(name=name,dtype=field.dtype.str,bytes_per_cell=field.dtype.itemsize,
            full_frame_bytes=z.size*field.dtype.itemsize))
raw_bytes=sum(field['full_frame_bytes'] for field in fields)
report=dict(passed=True,cells=z.size,retained_blob_bytes=record['blob']['bytes'],source_unchanged=True,
    all_saved_values_exact=True,staging_alias_removed_after_verified_commit=True,write_fsync_seconds=write_seconds,
    file_publication_and_readback_seconds=publication_seconds,recovery_and_numeric_readback_seconds=readback_seconds,
    worker_seconds=time.perf_counter()-started,terrain_generated=False,multistage_runtime_bound=False,
    profile_sha256=file_identity(profile)['sha256'],blob=record['blob'],
    retained_stage_schema_source_sha256=old['blob']['sha256'],retained_stage_schema_fields=fields,
    complete_stage_uncompressed_bytes=raw_bytes,archive_header_margin_bytes=65536,
    proposed_single_blob_bound_bytes=raw_bytes+65536,existing_blob_cap_bytes=64*1024**2,
    existing_blob_cap_covers_worst_case=raw_bytes+65536<=64*1024**2,
    code={rel:file_identity(R/rel)['sha256'] for rel in ('ChatGPT/world_model/checkpoint.py','ChatGPT/world_model/checkpoint_v2.py','v3_new_world/modeling/scripts/_scratch/measure_file_checkpoint_20261112.py')})
(a.out/'PUBLICATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
