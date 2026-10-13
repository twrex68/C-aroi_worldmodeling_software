"""Read complete source with authoritative prepared post-saddle ownership."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_fit_region_native_source_v1 import source_fields as original_fields


def source_fields(cfg,prep,keys):
    assert prep['passed'] and prep['full_driver_prepared']
    assert prep['inputs']['regional_source']==cfg['inputs']['regional_source']
    result=original_fields(cfg,prep,[k for k in keys if k!='saved_own'])
    if 'saved_own' in keys:
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            assert list(f['native_bbox'])==prep['native_bbox']
            own=f['owned'];assert own.dtype==np.bool_ and int(own.sum())==prep['owned_cells']
            if 'post_saddle_domain' in f.files:
                assert not (own & ~f['post_saddle_domain']).any()
                assert not (own & (f['ps_crest']|f['ps_spur'])).any()
            result['saved_own']=own
    return result
