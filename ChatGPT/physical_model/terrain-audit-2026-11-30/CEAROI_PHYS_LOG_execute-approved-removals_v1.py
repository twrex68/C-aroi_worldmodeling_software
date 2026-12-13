"""Execute only the author's approved D01/D02 file set after complete preflight."""
import gzip
import hashlib
import json
import shutil
import stat
import subprocess
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def identity(stream):
    digest = hashlib.sha256()
    size = 0
    while block := stream.read(65536):
        digest.update(block)
        size += len(block)
    return dict(sha256=digest.hexdigest(), bytes=size)


def check(path, expected):
    assert path.is_file() and not path.is_symlink(), str(path)
    assert stat.S_ISREG(path.stat().st_mode), str(path)
    with path.open('rb') as stream:
        actual = identity(stream)
    assert actual == {k: expected[k] for k in ('sha256', 'bytes')}, str(path)
    return actual


def main(a):
    assert declared.record()['declaration']['no_world_region']
    root = a.root.resolve()
    relative = 'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_retention-review-batch-1_v1.json'
    manifest = root/relative
    raw = manifest.read_bytes()
    committed = subprocess.check_output(['git', 'show', 'HEAD:'+relative], cwd=root)
    assert raw == committed, 'Approved manifest changed'
    digest = hashlib.sha256(raw).hexdigest()
    registry = json.loads((root/'ChatGPT/world_model/obligations/REGISTRY.json').read_bytes())
    approval = next(r for r in registry['obligations'] if r['obligation_id']=='OBL-20261130-APPROVED-D01-D02')
    assert approval['approved_manifest_sha256'] == digest
    assert approval['approved_sets'] == ['D01', 'D02'] and approval['status']=='CURRENT'
    assert (root/approval['source_file']).read_text(encoding='utf-8').splitlines()[1] == approval['author_verbatim']
    doc = json.loads(raw)
    groups = {r['id']: r for r in doc['proposals']}
    assert set(groups) == {'D01', 'D02'}
    cdir = root/'.tmp-audit-document'
    assert cdir.resolve().is_relative_to(root) and cdir.resolve() == cdir
    expected_names = {'checkpoint.docx', 'checkpoint.pdf'} | {f'page-{n}.png' for n in range(1, 9)}
    assert {Path(r['path']).name for r in groups['D01']['files']} == expected_names
    assert len(groups['D01']['files']) == 10
    target_f = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r67/out/CEAROI_PHYS_LOG_oversized-metadata-documents_v1.json')
    assert len(groups['D02']['files']) == 1 and Path(groups['D02']['files'][0]['path']) == target_f
    assert target_f.resolve() == target_f
    targets = groups['D01']['files'] + groups['D02']['files']
    for row in targets:
        path = Path(row['path'])
        if row in groups['D01']['files']:
            assert path.resolve().parent == cdir and path.name in expected_names
        else:
            assert path.resolve() == target_f
        check(path, row)
    for name in groups['D01']['keep']:
        assert Path(name).is_file(), name
    assert (root/'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_checkpoint-document-builder_v1.py').is_file()
    compressed = Path(groups['D02']['keep']['path'])
    check(compressed, groups['D02']['keep'])
    with gzip.open(compressed, 'rb') as stream:
        assert identity(stream) == {k: groups['D02']['files'][0][k] for k in ('sha256', 'bytes')}
    owner = json.loads((target_f.parents[2]/'code_r67_owner.result.json').read_bytes())
    assert owner['accounting']['active_processes'] == 0
    record = dict(approval_id=approval['obligation_id'], manifest_sha256=digest,
        retained_gzip=groups['D02']['keep'], verified_full_decompression=True,
        status='PREFLIGHT_PASSED', removed=[], logical_bytes_removed=0,
        free_bytes_before={v: shutil.disk_usage(v).free for v in ('C:/', 'F:/')},
        physical_reclaimed_bytes='NOT_ATTRIBUTED; free-space changes can include other activity')
    receipt = a.out/'APPROVED-REMOVALS.json'
    def save():
        receipt.write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    save()
    for row in targets:
        path = Path(row['path'])
        check(path, row)
        path.unlink()  # Exact validated regular files only; never recursive.
        record['removed'].append(row)
        record['logical_bytes_removed'] += row['bytes']
        save()
    assert len(record['removed']) == 11 and all(not Path(r['path']).exists() for r in targets)
    assert compressed.is_file() and manifest.is_file()
    record['status'] = 'COMPLETE'
    record['free_bytes_after'] = {v: shutil.disk_usage(v).free for v in ('C:/', 'F:/')}
    save()
    print(json.dumps(dict(status=record['status'], removed_files=11,
        logical_bytes_removed=record['logical_bytes_removed'], retained_gzip_verified=True)))


if __name__ == '__main__':
    dispatch(main)
