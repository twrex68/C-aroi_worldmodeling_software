"""Compare selected manufactured terrain checkpoints without decoding arrays."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from numpy.lib.format import read_array
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def digest(stream):
    h = hashlib.sha256()
    while block := stream.read(65536):
        h.update(block)
    return h.hexdigest()


def file_id(p):
    with p.open('rb') as f:
        return dict(sha256=digest(f), bytes=p.stat().st_size)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base = Path('F:/LP-terrain/ChatGPT/world_model/evidence/nh119')
    records = []
    for name in ('canyon_r4', 'canyon_r5'):
        folder = base/name/'out'
        build = json.loads((folder/'BUILD.json').read_bytes())
        sources = []
        for source, expected in build['sources'].items():
            path = a.root/'ChatGPT/world_model'/source
            current = file_id(path) if path.is_file() else None
            sources.append(dict(source=source, expected=expected, current=current,
                current_matches=current == expected))
        records.append(dict(run=name, build_record=file_id(folder/'BUILD.json'),
            family=build['family'], shape=build['shape'], sources=sources,
            visual_qualified=build['visual_qualified'], author_accepted=build['author_accepted'],
            propagation_allowed=build['propagation_allowed'],
            dataset_files=[dict(path=str(p), bytes=p.stat().st_size)
                for p in sorted(folder.glob('*.npz'))]))
    folder = base/'canyon_r5/out'
    paths = [folder/'phase-2.npz', folder/'restart.npz']
    members = []
    for path in paths:
        with ZipFile(path) as z:
            rows = {}
            for info in z.infolist():
                assert info.file_size < 100_000_000
                with z.open(info) as f:
                    rows[info.filename] = dict(bytes=info.file_size, sha256=digest(f))
        members.append(rows)
    names = sorted(set(members[0]) | set(members[1]))
    differences = [n for n in names if members[0].get(n) != members[1].get(n)]
    metadata = []
    for path in paths:
        with ZipFile(path) as z, z.open('metadata.npy') as stream:
            metadata.append(json.loads(str(read_array(stream, allow_pickle=False))))
    changes = []
    def compare(left, right, prefix=''):
        if isinstance(left, dict) and isinstance(right, dict):
            for key in sorted(set(left) | set(right)):
                compare(left.get(key), right.get(key), prefix+'.'+key if prefix else key)
        elif left != right:
            changes.append(dict(field=prefix, phase_value=left, restart_value=right))
    compare(*metadata)
    result = dict(records=records, compared=[dict(path=str(p), **file_id(p)) for p in paths],
        changed_members=differences, unchanged_members=[n for n in names if n not in differences],
        member_identities=members, metadata_changes=changes,
        decoded_members=['metadata.npy'], terrain_arrays_decoded=False, producers_executed=False,
        deletion_approved=False,
        limitation='Exact member equality/difference only. Does not establish semantic redundancy or all-consumer closure.')
    (a.out/'TERRAIN-DATASET-CHECK.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(compared_runs=2, changed_checkpoint_members=differences,
        unmatched_current_sources={r['run']:[s['source'] for s in r['sources'] if not s['current_matches']] for r in records},
        metadata_changes=changes, removals=0, terrain_arrays_decoded=False)))


if __name__ == '__main__':
    dispatch(main)
