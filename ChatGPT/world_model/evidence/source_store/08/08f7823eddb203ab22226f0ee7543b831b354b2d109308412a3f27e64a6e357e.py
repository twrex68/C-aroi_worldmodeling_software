"""Verify delivered initial starts, global seed context and crop invariance."""
from pathlib import Path
import numpy as np
import carrand_source_noise_v1 as noise
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_seeded_starts_verification_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for row in cfg['inputs'].values():
        if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Input identity mismatch')
    context=load_json(ROOT/cfg['inputs']['context']['path'])
    starts=load_json(ROOT/cfg['inputs']['starts']['path'])
    if not all(c['passed'] for c in starts['checks']):raise ValueError('Producer has failed checks')
    checks=[]
    def check(name,value,**metrics):checks.append(dict(check=name,passed=bool(value),**metrics))
    # Different strip boundaries, reverse request order and an overlapping
    # window check native-coordinate/normalization invariance. This is a
    # repeatability check, not an independent full-sheet legacy zoom run.
    windows=list(reversed(starts['windows']))
    boxes=[w['bbox'] for w in windows]
    small=[boxes[0][0]+7,boxes[0][1]-9,boxes[0][2]+5,boxes[0][3]-11]
    actual,stats=noise.value_windows(context['native_shape'],3.,('lp','uplift_field_v2','seed'),boxes+[small],octaves=2,block_rows=7)
    check('global_normalization_retained',stats['global_cells']==62029824 and stats['seed_keys']==starts['noise']['seed_keys'])
    check('overlapping_window_same_values',np.array_equal(actual[-1],actual[0][7:-9,5:-11]))
    for win,seed in zip(windows,actual):
        path=ROOT/win['payload']['path']
        check(win['id']+'_payload_identity',file_identity(path)['sha256']==win['payload']['sha256'])
        with np.load(path,allow_pickle=False) as f:a={k:f[k] for k in f.files}
        error=float(np.max(np.abs(a['seed_noise']-seed)))
        check(win['id']+'_native_noise_partition_invariant',error<=2e-6,max_abs_error=error)
        source=next(w for w in context['windows'] if w['id']==win['id'])
        raw_path=ROOT/source['payload']['path']
        check(win['id']+'_raw_context_identity',file_identity(raw_path)['sha256']==source['payload']['sha256'])
        with np.load(raw_path,allow_pickle=False) as f:raw={k:f[k] for k in f.files}
        m=np.isin(raw['cls'],(5,6)) & ~a['source_protect']
        # Independently assemble the original C26 low-start expression from
        # raw z13 and globally checked minima, without the saved prefix height.
        minima=np.zeros(raw['cls'].shape,np.float32)
        for kind,code in (('lone_stamp',5),('hill_stamp',6)):
            for row in context['components'][kind]['records']:
                minima[(raw['cls']==code)&(raw[kind+'_label']==row['label'])]=row['z13_min']
        expected=raw['reference'].copy()
        expected[m]=minima[m]+.12*(raw['z13'][m]-minima[m])+5.0*seed[m]
        difference=float(np.max(np.abs(expected-a['z_start_before_uplands'])))
        check(win['id']+'_raw_input_start_formula',difference<=.001,max_abs_m=difference)
        check(win['id']+'_held_raw_reference',np.array_equal(a['z_start_before_uplands'][~m],raw['reference'][~m]))
    check('partial_terms_not_runnable',starts['runnable_uplift_field'] is False and starts['fresh_stage_c_complete'] is False)
    for key,row in cfg['inputs'].items():check('unchanged_'+key,file_identity(ROOT/row['path'])['sha256']==row['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,
        global_normalization=stats,fresh_stage_c_complete=False,
        scope='Saved fresh stamp-start formulas checked from raw inputs; native noise request/strip invariance. Full legacy noise reference comparisons are the four small producer fixtures, not a full-native byte-equivalence proof.'))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(noise.__file__),Path(seeds.__file__))))
