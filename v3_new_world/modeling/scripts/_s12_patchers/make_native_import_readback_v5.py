"""Extend the installed native readback with an opt-in derivative comparison.

REUSE CHECK: v4 already verifies source coverage and hashes, and reads saved
NPZ members independently of the producer. Retain those helpers and add only
the explicit equal-lift derivative contract, not another source checker.
"""
import hashlib
import os
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
SOURCE=HERE/'_scratch/native_import_restart_readback_20261025_v4.py'
TARGET=HERE/'_scratch/native_import_restart_readback_20261029_v5.py'
EXPECTED='e8f8ce21f27c21a1423035000f442e3d0659c07f6039fdc9deaa29afc4c932d6'
ADDITION=r'''


def bed_derivative_main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--bed-derivative',action='store_true')
    for key in ('profile','config','out','owner','receipt'):
        ap.add_argument('--'+key,required=True)
    a=ap.parse_args(); started=time.perf_counter()
    receipt=Path(a.receipt)
    if receipt.exists(): raise ValueError('Fresh derivative readback receipt required')
    import sys,traceback
    def failed(kind,value,tb):
        with receipt.with_suffix('.failure.json').open('x',encoding='utf-8') as f:
            json.dump(dict(passed=False,error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2)
            f.flush();os.fsync(f.fileno())
    sys.excepthook=failed
    config=read_json(Path(a.config)); cfg=read_json(Path(a.profile)); shape=tuple(cfg['native_shape_yx'])
    if digest(Path(a.profile))!=config['source_profile_sha256']: raise ValueError('Source profile changed')
    rollout=read_json(ROOT/cfg['rollout']['path']); groups=len(rollout['groups'])
    source_coverage(Path(a.profile),config['source_profile_sha256'],groups,shape,
                    cfg['rollout']['tiles'],groups,cfg['rollout']['tiles'])
    old=ROOT/config['source_field']['path']; out=Path(a.out); slug=cfg['sheet']
    field=out/(slug+'_uplift_field.npz'); table=read_json(out/(slug+'_uplift_table.json'))
    report=table['verified_native_import']; provenance=read_json(out/'PROVENANCE.json')
    owner=read_json(Path(a.owner+'.result.json')); start=read_json(Path(a.owner+'.start.json'))
    assert owner['state']=='WORKER_EXITED' and owner['exit_code']==0
    assert owner['accounting']['active_processes']==0
    assert owner['accounting']['reported_peak_job_memory_bytes']<=start['limits']['memory_bytes']==8589934592
    assert table['producer']=='l3_uplift_field_v35.py' and table['terrain_complete'] is False
    assert provenance['run']['return_code']==0 and provenance['run']['command'][0].endswith(table['producer'])
    assert digest(old)==config['source_field']['sha256']
    assert digest(field)==report['npz_sha256']
    assert report['effective_source_derivative']['config_sha256']==digest(Path(a.config))
    assert report['bed_completion']['config']['config_sha256']==digest(Path(a.config))
    for ref in (config['assembler'],config['trace'],config['trace_driver']):
        assert digest(ROOT/ref['path'])==ref['sha256']
    verified={}; changed_fields={}; maximum_increment_error=0.
    with np.load(old,allow_pickle=False) as baseline,np.load(field,allow_pickle=False) as saved:
        assert set(saved.files)==set(baseline.files)|{'source_stamp_bed_completion_m'}
        delta=saved['source_stamp_bed_completion_m']; mask=delta>0
        assert delta.shape==shape and delta.dtype==np.float64 and np.isfinite(delta).all() and (delta>=0).all()
        expected_changes=sum(r['changed_cells'] for r in report['bed_completion']['rows'])
        assert int(mask.sum())==report['bed_completion']['changed_cells']==expected_changes
        for k in saved.files:
            current=saved[k]
            assert current.shape==shape
            hashed=hashlib.sha256(memoryview(current).cast('B')).hexdigest()
            assert hashed==report['fields'][k]
            verified[k]=hashed
            if k=='source_stamp_bed_completion_m': continue
            prior=baseline[k]; assert prior.dtype==current.dtype
            if k not in ('z_start','ceiling','lone_target'):
                assert hashlib.sha256(memoryview(prior).cast('B')).hexdigest()==hashed,k
            else:
                assert current[~mask].tobytes()==prior[~mask].tobytes(),k
                error=float(np.abs(current[mask]-prior[mask]-delta[mask]).max())
                maximum_increment_error=max(maximum_increment_error,error)
                assert error<1e-9 and np.isfinite(current[mask]).all(),k
                assert np.all(current[mask]<=8424.),k
                changed_fields[k]=int(np.count_nonzero(current[mask]!=prior[mask]))
        assert all(n==expected_changes for n in changed_fields.values())
        for k in ('protect','source_design_fixed','source_fixed_bank','source_bank_active','source_selected_water'):
            assert not np.any(saved[k]&mask),k
        assert np.all(saved['source_cls'][mask]==5)
        assert np.all(saved['u_shape'][mask]>0)
        targets=saved['lone_target']; old_targets=baseline['lone_target']
        for row in report['bed_completion']['rows']:
            y,x=row['source_yx']
            assert abs(targets[y,x]-row['core_target_after_m'])<1e-9
            assert old_targets[y,x]==row['core_target_before_m']
    result=dict(schema='native-source-bed-derivative-readback-v1',passed=True,
        seconds=time.perf_counter()-started,source_tiles=cfg['rollout']['tiles'],
        generation=out.name,source_field_sha256=digest(old),npz_sha256=digest(field),
        unchanged_fields=len(verified)-4,changed_fields=changed_fields,
        maximum_increment_error_m=maximum_increment_error,member_hashes=verified,
        held_water_bank_changes=0,range_changes=0,terrain_complete=False)
    with receipt.open('x',encoding='utf-8') as f:
        json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
'''

def main():
    raw=SOURCE.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
    body=raw.decode().replace('\r\n','\n')
    marker='if __name__ == "__main__":\n    if "--full-source" in __import__("sys").argv[1:]:'
    assert body.count(marker)==1
    body=body.replace(marker,ADDITION+'\n\nif __name__ == "__main__":\n    if "--bed-derivative" in __import__("sys").argv[1:]:\n        bed_derivative_main()\n    elif "--full-source" in __import__("sys").argv[1:]:',1)
    if TARGET.exists(): assert TARGET.read_text(encoding='utf-8')==body
    else:
        with TARGET.open('x',encoding='utf-8',newline='\n') as f:
            f.write(body);f.flush();os.fsync(f.fileno())

if __name__=='__main__': main()
