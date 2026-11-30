"""Fresh source-only custody checks for the fully read fixed160 cohort."""
import collections
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

MAIN = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/scratchnext_r1/out/CEAROI_PHYS_LOG_scratch-next-source-reading-index_v1.json')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(INDEX.read_bytes()) == '9c3613f24dc6a2bd4031cf5d6cb3d68c1fb804337bb6f2f08002bdcb30675b2e'
    index = json.loads(INDEX.read_text(encoding='utf-8'))
    assert index['identity_count'] == 160 and index['source_bytes'] == 10265209
    assert len(index['packets']) == 59 and not index['errors']
    assert index['delta_reconstruction_checked']
    source_scope = Path(index['source_scope'])
    assert sha(source_scope.read_bytes()) == index['source_scope_sha256'] == 'b7e280680bb03c7d57e1e7b2cf68d0f14189a5f38d2150a2b3f32e946f15de97'
    rows = []; known = set(); errors = []
    for item in index['identities']:
        h = item['sha256']; raw = Path(item['source_capture_path']).read_bytes()
        assert sha(raw) == h and len(raw) == item['bytes']
        if item['baseline_sha256']:
            assert item['mode'] == 'ALL_LITERAL_SOURCE_DELTAS' and item['baseline_sha256'] in known
        else:
            assert item['mode'] == 'FULL_BASELINE'
        aliases = []
        for alias in item['aliases']:
            if not alias.startswith('PROJECT:'):
                continue
            p = MAIN / alias[len('PROJECT:'):].replace('\\', '/')
            try:
                candidate = p.read_bytes(); digest = sha(candidate)
                aliases.append(dict(alias=alias, path=str(p), bytes=len(candidate), sha256=digest,
                                    matches=digest == h and len(candidate) == item['bytes']))
            except OSError as exc:
                aliases.append(dict(alias=alias, path=str(p), error=str(exc), matches=False))
        if not any(x['matches'] for x in aliases):
            errors.append(dict(sha256=h, kind='NO_FRESH_EXACT_ALIAS', aliases=aliases))
        rows.append(dict(sha256=h, path=item['path'], bytes=item['bytes'], aliases=item['aliases'], family=item['family'],
            semantic_review='COMPLETE_SOURCE_BODY_READ' if item['mode'] == 'FULL_BASELINE' else 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',
            baseline_sha256=item['baseline_sha256'], source_capture_path=item['source_capture_path'],
            fresh_alias_checks=aliases, reading_packets=[p['number'] for p in index['packets'] if h in p['sources']]))
        known.add(h)
    packets = []
    for item in index['packets']:
        p = Path(item['path']); raw = p.read_bytes()
        assert sha(raw) == item['sha256']
        packets.append(dict(index=item['number'], path=str(p), bytes=len(raw), sha256=sha(raw)))
    assert len(known) == 160 and len({x['family'] for x in rows}) == 49 and not errors, errors
    result = dict(scope='PARENT_AUTHORIZED_FROZEN_SCRATCH_NEXT160_ONLY', index=str(INDEX), index_sha256=sha(INDEX.read_bytes()),
        source_scope=str(source_scope), source_scope_sha256=index['source_scope_sha256'],
        semantic_reading='Original packets000-058 fully read, every full baseline, literal removal/insertion and embedded dynamic payload. Packet007 reread after truncated combined display. No AST-only semantic promotion.',
        reading_order_is_authority=False, delta_reconstruction_checked=True,
        identities=160, source_bytes=10265209, families=49,
        states=dict(collections.Counter(x['semantic_review'] for x in rows)), records=rows, packets=packets,
        errors=errors, target_imports=0, target_executions=0, world_cells_read=0,
        source_presence_is_execution=False, currentness_or_acceptance_inferred=False, transitive_body_expansion=0)
    dest = a.out / 'CEAROI_PHYS_LOG_scratch-next-source-coverage_v1.json'
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(identities=160, source_bytes=10265209, families=49, states=result['states'], errors=errors,
                         map_sha256=sha(dest.read_bytes()))), flush=True)

if __name__ == '__main__':
    dispatch(main)
