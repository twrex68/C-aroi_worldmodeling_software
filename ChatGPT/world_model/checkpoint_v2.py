"""File publication extension of the existing immutable checkpoint journal.

REUSE CHECK: checkpoint v1 owns schema, recovery and metadata publication;
safe_io owns streaming identity and path validation. Only the owned staging
file replaces the full byte buffer. Existing byte commits remain unchanged.
"""
from pathlib import Path
import os
from .checkpoint import CheckpointStore, publish_bytes
from .completion import canonical_bytes
from .contracts import ContractError
from .safe_io import file_identity, resolve_asset


class FileCheckpointStore(CheckpointStore):
    def commit_file(self, source, state, *, on_phase=None):
        """Publish an owned staging file and consume its alias after readback.

        Failure preserves the staging file and any uncommitted blob. Recovery
        ignores both until a verified commit exists. Streaming hashes bound
        memory independently of blob size. Caller still owns the writer lock.
        """
        source=Path(source)
        if not source.is_absolute():source=self.root/source
        try:relative=source.relative_to(self.root).as_posix()
        except ValueError as exc:raise ContractError('Checkpoint staging path escapes journal') from exc
        if not relative.startswith('staging/') or not isinstance(state,dict):
            raise ContractError('Owned staging file and explicit state required')
        source=resolve_asset(self.root,relative)
        # Windows requires a writable handle for durable flush. This is the
        # caller's owned staging file, not a shared source input.
        with source.open('r+b') as stream:stream.flush();os.fsync(stream.fileno())
        identity=file_identity(source)
        if identity['bytes']>self.max_blob_bytes:raise ContractError('Checkpoint file exceeds blob limit')
        records=self.recover();sequence=len(records)+1
        if sequence>self.max_entries:raise ContractError('Checkpoint entry budget exhausted')
        record={'schema':'checkpoint-commit-v1','_meta':'Immutable worker checkpoint','sequence':sequence,
            'signature':self.signature,'previous':file_identity(self.root/f'commit-{sequence-1:06}.json')['sha256'] if records else None,
            'blob':dict(path=f"blobs/{identity['sha256']}.bin",**identity),'state':state}
        encoded=canonical_bytes(record)+b'\n'
        if len(encoded)>1024*1024:raise ContractError('Checkpoint state exceeds metadata limit')
        blob=self.root/record['blob']['path'];blob.parent.mkdir(parents=True,exist_ok=True)
        if not blob.parent.resolve().is_relative_to(self.root):raise ContractError('Checkpoint blob directory escapes journal')
        if on_phase:on_phase('blob_flushed')
        if file_identity(source)!=identity:raise ContractError('Staging file changed before publication')
        if not blob.exists():os.link(source,blob)
        if on_phase:on_phase('blob_published')
        if file_identity(resolve_asset(self.root,record['blob']['path']))!=identity:
            raise ContractError('Published checkpoint file failed readback')
        publish_bytes(self.root/f'commit-{sequence:06}.json',encoded,on_phase=on_phase,label='commit')
        if self.recover()[-1]!=record:raise ContractError('Checkpoint journal failed readback')
        # Only the checked staging alias is removed. The verified journal blob
        # retains the same bytes, including after process interruption here.
        source.unlink()
        return record
