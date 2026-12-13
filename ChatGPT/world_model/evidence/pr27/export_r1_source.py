"""Index the terrain footprint common to both independently checked P9 isthmus trials."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASE = HERE.parent / 'lp27/BINDING_INPUTS.json'
BUILD = HERE.parent / 'pi27/build_r3/out'
PROOF = HERE.parent / 'pi27/read_r2/out/READBACK.json'
BOX = [6433, 3263, 6714, 3550]
OBLIGATION = 'OBL-R127-1-P9'


def verify(path, target):
    actual = file_identity(path)['sha256']
    if target != actual:
        raise ValueError(f'Source identity changed at {path}')
    return actual


def export(out):
    declared.require_inside('lp', BOX, root=Path(os.environ['CEAROI_ROOT']))
    gate = declared.record()
    verify(BASE, gate['declaration']['binding_inputs_sha256'])
    current = load_json(BASE)
    assert current['registry_sha256'] == gate['registry_sha256']
    for name, expected in current['files'].items():
        verify(ROOT / name, expected)
    results = load_json(PROOF)
    assert results['status'] == 'PASS' and results['build'] == 'build_r3'
    inputs = {PROOF.relative_to(ROOT).as_posix(): verify(PROOF, 'cfc4fa1c466fcf05e9dd3c6dd489b7bfe2da5a49223d91384de6e6fa93551b21'),
              (BUILD/'BUILD.json').relative_to(ROOT).as_posix(): verify(BUILD/'BUILD.json',
                    '76fd49c594fb7a2dbe607a155f6219882b1fb3b7547d274ff1dad497f7413713')}
    masks = []
    for case, trial in zip(results['cases'], load_json(BUILD/'BUILD.json'), strict=True):
        journal = BUILD / trial['folder'] / 'journal'
        commit = journal / 'commit-000001.json'
        record = load_json(commit)
        path = resolve_asset(journal, record['blob']['path'])
        inputs[commit.relative_to(ROOT).as_posix()] = file_identity(commit)['sha256']
        inputs[path.relative_to(ROOT).as_posix()] = verify(path, record['blob']['sha256'])
        assert record['state']['native_bbox'] == BOX and record['state']['basin'] == 'P9'
        assert record['state']['ruled_leg']['direction'] == 'E' and case['ocean_edges'] == ['east']
        assert case['unintended_sinks'] == case['extra_wet_contacts'] == case['changed_wet_dry_cells'] == 0
        with np.load(path, allow_pickle=False) as fields:
            mask = np.isfinite(fields['surface_m'])
            assert mask.sum() == case['finite_cells']
            assert np.count_nonzero(mask & fields['source_basin']) == case['source_basin_cells_in_surface']
            assert np.count_nonzero(~mask & fields['source_basin']) == case['remaining_source_cells']
            masks.append(mask)
    assert len(masks) == 2
    np.testing.assert_array_equal(*masks)
    mask = masks[0]
    spans = []
    for y, line in enumerate(mask, BOX[0]):
        edges = np.flatnonzero(np.diff(np.r_[False, line, False]))
        for left, right in edges.reshape(-1, 2):
            spans.append([y, BOX[1] + int(left), y + 1, BOX[1] + int(right)])
    locator = dict(type='bboxes', yxyx_list=spans,
                   note='Finite native surface common to both P9 isthmus engineering trials. '
                        'The authored constraints are its source basin, eastward drainage and shore receiver.')
    result = dict(obligation_id=OBLIGATION, basin='P9', native_bbox=BOX, native_cells=int(mask.sum()),
                  source_basin_cells=case['source_basin_cells'], source_basin_cells_in_surface=case['source_basin_cells_in_surface'],
                  mountain_source_cells_outside=case['remaining_source_cells'], trial_mouth_yx=case['mouth_yx'],
                  ruled_east_shore_witness_yx=record['state']['ruled_leg']['ledger_point_yx'], locator=locator, inputs=inputs)
    out.mkdir(exist_ok=True, parents=True)
    (out/'P9_LOCATOR.json').write_text(json.dumps(result, indent=1)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','out','work'):
        parser.add_argument('--'+key, type=Path, required=True)
    export(parser.parse_args().out)
