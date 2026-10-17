"""Preserved two-entry journal segments around unchanged v4 numerical growth.

Each fresh segment seeds the exact parent's blob and links its original commit
by hash. Rebase only journal sequence numbers; retain global step, float64 state,
pit baseline, records, crest history and algorithm signature without alteration.
"""
from contextlib import contextmanager
from pathlib import Path
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
from world_model.checkpoint import CheckpointStore
from world_model.supervisor import directory_usage
import saral_driver_growth_state_v4 as STATE


def ref(path):return dict(path=Path(path).relative_to(ROOT).as_posix(),**file_identity(path))


@contextmanager
def segment(path,parent_commit,parent_blob,output_root,output_limit,max_entries=2):
    path=Path(path);journal=path.with_suffix('.journal');root=Path(output_root)
    if journal.exists() or path.exists():raise ValueError('Fresh segment required')
    cp=bound(parent_commit);bp=bound(parent_blob);parent=load_json(cp)
    if file_identity(bp)!={k:parent['blob'][k] for k in ('sha256','bytes')}:
        raise ValueError('Parent commit/blob mismatch')
    if cp.parent/parent['blob']['path']!=bp:raise ValueError('Parent blob path differs')
    if parent['state']['schema']!='saral-driver-state-v2' or parent['state']['done']<1:
        raise ValueError('Unsupported parent state')
    class BoundedSegmentStore(CheckpointStore):
        def commit(self,raw,state,**kwargs):
            # Existing bytes plus both temporary and published hardlink names can
            # be observed by the supervisor. Refuse before writing either name.
            used=directory_usage(root,max_files=4096)
            if used+2*len(raw)+65536>output_limit:
                raise ValueError('Segment output reservation exceeded before publication')
            return super().commit(raw,state,**kwargs)
    store=BoundedSegmentStore(journal,parent['signature'],max_blob_bytes=126*1048576,max_entries=max_entries)
    seed=store.commit(bp.read_bytes(),parent['state'])
    link=path.parent/'CARRAND_SEGMENT_PARENT_v1.json'
    write_new_json(link,dict(passed=True,parent_commit=parent_commit,parent_blob=parent_blob,
        seed_commit=ref(journal/'commit-000001.json'),seed_blob=ref(journal/seed['blob']['path']),
        global_step=parent['state']['done'],signature=parent['signature'],
        scope='Exact parent state retained. Only local journal numbering restarts; no original history or array is removed.'))
    original=STATE._store
    def scoped_store(requested,signature,max_blob_bytes):
        if Path(requested).with_suffix('.journal')!=journal or signature!=parent['signature'] or max_blob_bytes!=126*1048576:
            raise ValueError('Segment consumer signature or path differs')
        return store
    STATE._store=scoped_store
    try:yield store,link
    finally:STATE._store=original
    if file_identity(cp)!={k:parent_commit[k] for k in ('sha256','bytes')} or file_identity(bp)!={k:parent_blob[k] for k in ('sha256','bytes')}:
        raise ValueError('Original parent modified')
