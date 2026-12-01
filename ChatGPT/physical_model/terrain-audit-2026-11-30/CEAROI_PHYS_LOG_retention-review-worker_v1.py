"""Bounded retention evidence: source hashes, selected metadata and no deletions."""
import ast
import gzip
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def digest(stream):
    h = hashlib.sha256()
    size = 0
    while True:
        block = stream.read(65536)
        if not block:
            return dict(sha256=h.hexdigest(), bytes=size)
        h.update(block)
        size += len(block)


def file_digest(path):
    with path.open('rb') as stream:
        return digest(stream)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    root = a.root
    catalog_path = root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json'
    catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
    sources = []
    for name, record in catalog['sources'].items():
        path = root/name
        observed = file_digest(path) if path.is_file() else None
        sources.append(dict(path=str(path), expected=record['identity'], observed=observed,
            matches=observed == record['identity'], preserved_commit=record.get('preserved_commit')))
    adapter = root/'ChatGPT/world_model/district_carver.py'
    body = adapter.read_text(encoding='utf-8')
    tree = ast.parse(body)
    imports = sorted({node.module for node in ast.walk(tree)
                      if isinstance(node, ast.ImportFrom) and node.module} |
                     {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
                      for alias in node.names})
    dependencies = dict(path=str(adapter), imports=imports,
        contains_v153_path='l3_plains_stage_v153.py' in body,
        scope='Static direct imports and one literal only; not complete dynamic dependency closure.')
    render = root/'.tmp-audit-document'
    proposed = []
    for name in ['checkpoint.docx', 'checkpoint.pdf'] + [f'page-{n}.png' for n in range(1, 9)]:
        path = render/name
        assert path.is_file(), str(path)
        proposed.append(dict(path=str(path), **file_digest(path)))
    raw = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r67/out/CEAROI_PHYS_LOG_oversized-metadata-documents_v1.json')
    compressed = raw.with_suffix(raw.suffix+'.gz')
    raw_id = file_digest(raw)
    with gzip.open(compressed, 'rb') as stream:
        restored = digest(stream)
    assert restored == raw_id
    owner_path = raw.parents[2]/'code_r67_owner.result.json'
    owner = json.loads(owner_path.read_text(encoding='utf-8'))
    assert owner['accounting']['active_processes'] == 0
    rejected_path = root/'ChatGPT/world_model/profiles/worlds/cearoi/rejected_terrain_v1.json'
    rejected = json.loads(rejected_path.read_text(encoding='utf-8'))
    held = []
    for experiment in rejected['experiments']:
        for asset in experiment.get('assets', []):
            path = Path(asset['path'])
            held.append(dict(path=str(path), recorded_bytes=asset.get('bytes'),
                current_bytes=path.stat().st_size if path.is_file() else None,
                reason=experiment['reason'], decision='HOLD_HISTORY_PENDING_DEPENDENCY_AND_DIAGNOSTIC_REVIEW'))
    result = dict(scope='Exact F3 source catalog, current adapter, ten render files, one raw/gzip pair and rejected-asset metadata only',
        f3_sources=sources, current_adapter=dependencies,
        proposals=[dict(id='D01', approval=False, files=proposed,
            total_bytes=sum(row['bytes'] for row in proposed),
            keep=[str(render/'build_checkpoint.py'),
                  str(root/'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_audit-checkpoint_v1.odt')]),
            dict(id='D02', approval=False, files=[dict(path=str(raw), **raw_id)],
                keep=dict(path=str(compressed), **file_digest(compressed)),
                decompression_matches=True, original_owner=owner['state'],
                current_consumer_absence_proven=False,
                consequence='Historical checkers using the raw path require exact restoration before replay.')],
        held_rejected_assets=held, deletion_count=0, source_or_data_moves=0,
        terrain_cells_decoded=0, source_code_executed=False,
        limitation='Rejected status does not prove an asset unnecessary. Full consumer closure is not claimed.')
    (a.out/'CEAROI_PHYS_LOG_retention-review-batch-1_v1.json').write_text(
        json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(f3_sources=len(sources), f3_source_matches=sum(s['matches'] for s in sources),
        render_files=len(proposed), render_bytes=sum(r['bytes'] for r in proposed),
        raw_bytes=raw_id['bytes'], compressed_bytes=compressed.stat().st_size,
        rejected_assets_held=len(held), rejected_bytes_recorded=sum(r['recorded_bytes'] or 0 for r in held),
        removals=0, terrain_cells_decoded=0)))


if __name__ == '__main__':
    dispatch(main)
