"""Capture three explicitly referenced code payloads and one missing temp base."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


SOURCES = {
    'medium_chain_v34.patch': 'd413d85bb8c1f712293b542fe0be7083862202260a63ab3ea8aef39e25d037f0',
    'blocks/uplift_v11_canyons.txt': '502422cb97f2f5c737bd7bbcec220d45c921b1cadb227b27688c4362fba42fe1',
    'blocks/uplift_v13_canyons.txt': 'a81bfcbc502a70bb879eae37962226d3c0e362a9183093dfede7912a38f11bb0',
}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base = a.root / 'v3_new_world/modeling/scripts/_s12_patchers'
    records = []
    for number, (relative, expected) in enumerate(SOURCES.items()):
        path = base / relative
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected
        dest = a.out / ('CEAROI_PHYS_LOG_linked-payload-' + str(number) + '_v1.txt')
        dest.write_bytes(raw)
        records.append(dict(path=str(path), sha256=expected, bytes=len(raw), capture=str(dest),
                            state='CAPTURED_PENDING_ACTUAL_BODY_REVIEW',
                            original_extension=path.suffix, target_executed=False))
    missing = Path('C:/Users/Zakalwe/AppData/Local/Temp/claude/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/4a6a0a52-4611-489e-a654-373dc27d01b9/scratchpad/agent_C/build_bindings_all.py')
    result = dict(records=records, temp_base=dict(path=str(missing), exists=missing.exists(),
                                                body_read=False, frozen_hash_available=False),
                  target_imports=0, target_executions=0, world_cells_read=0,
                  semantic_review_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_linked-payload-capture_v1.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
