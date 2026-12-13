"""Two native physical domains for each complete inherited family body."""
import gc
import json
import time

import numpy as np

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.terrain_inherited import construct
from world_model.terrain_structure import construct as pristine


def main(a):
    assert declared.record()['declaration']['no_world_region']
    results = []
    for family, seed in (('canyon_mesa', 17), ('sharp_alpine', 43), ('hill_plain', 71)):
        smaller = None
        for size in (641, 769):
            y, x = np.mgrid[0:size, 0:size]*50.
            started = time.perf_counter()
            body = construct(family, x, y, seed)
            original = pristine(family, x, y, seed)
            assert np.isfinite(body['bedrock']).all()
            assert np.all(body['bedrock'] <= original['bedrock']+1.e-9)
            assert np.any(body['bedrock'] < original['bedrock']-10.)
            np.testing.assert_array_equal(body['displacement'], original['displacement'])
            np.testing.assert_array_equal(body['strata_datum'], original['strata_datum'])
            note = dict(family=family, shape=[size, size], pitch_m=50,
                seconds=time.perf_counter()-started, finite=True, nonraising=True,
                metadata=body['metadata'])
            if smaller is None:
                smaller = body['bedrock'].copy()
            else:
                difference = body['bedrock'][:641, :641]-smaller
                # Context effects are measured, never erased by a crop clamp.
                note['overlap_absolute_difference_p50_p99_max_m'] = np.percentile(abs(difference), [50, 99, 100]).tolist()
            results.append(note)
            del body, original, x, y
            gc.collect()
    (a.out/'INHERITED_PROOF.json').write_text(json.dumps(dict(passed=True,
        complete_domain_results=results, shape_acceptance=False), indent=2)+'\n')


if __name__ == '__main__':
    dispatch(main)
