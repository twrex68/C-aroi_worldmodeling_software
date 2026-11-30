"""Bind already read derivation and registry helper source identities."""
import json

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder = a.root / 'v3_new_world/modeling/derivations'
    paths = sorted(folder.glob('*.md'))
    assert len(paths) == 42, 'Reconcile the reviewed source set before extending it'
    helpers = a.root / 'ChatGPT/terrain_registry_review_20261125/checks'
    paths += [helpers / 'record_lp_routes.py', helpers / 'quote_review.py']
    rows = []
    for path in paths:
        rows.append(dict(path=str(path), identity=file_identity(path),
                         reviewed='COMPLETE_BODY_READ_BY_ROOT',
                         execution='NOT_EXECUTED_DURING_AUDIT'))
    dest = a.out / 'CEAROI_PHYS_LOG_derivation-identities_v1.json'
    dest.write_text(json.dumps(dict(records=rows, terrain_generated=False),
                               indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
