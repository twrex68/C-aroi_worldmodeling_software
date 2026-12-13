"""Test how much of the former shared northern reservoir outflow each new branch could pass."""
import os
from pathlib import Path

import numpy as np

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from extension import HERE, POLICY, dispatch, publish_files, save
from turns import lake_source


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY)
    store=Path(policy['destination'])
    nav=load_json(store/'restart/inland/cargo-operating-controls-v1.json')
    prior=load_json(store/'restart/inland/cargo-round-trip-verified-v1.json')
    path=data/'v3_new_world/modeling/intermediates/rf1/l8_routing_20260924_v16_p2d_lp'
    asset=path/'lp_l8.npz'
    assert file_identity(asset)==prior['historical_saral_sensitivity']['source_archive']
    doc=load_json(path/'lp_l8_report.json')
    merged=next(r for r in doc['ruled_lakes'] if r['lakes']==[1])
    outlet=tuple(merged['exit_yx'])
    with np.load(asset) as z:
        label=z['reservoir']
        old_label=label[outlet]
        assert old_label>0
        share={}
        for lake in ('carrand','wuran','osul','saral'):
            origin,cells,stage,_=lake_source(data,lake)
            iy,ix=np.nonzero(np.isfinite(cells))
            iy+=origin[0];ix+=origin[1]
            share[lake]=float(np.mean(label[iy,ix]==old_label))
        flat=np.ravel_multi_index(outlet,label.shape)
        idx=z['river_idx']
        pos=np.searchsorted(idx,flat)
        assert idx[pos]==flat
        q=z['river_Q_phase_m3s'][pos].astype(float)
        mean=float(z['Q_ann_m3s'][outlet])
        assert q.shape==(16,) and np.all(q>0) and abs(mean-q.mean())<.1
        assert abs(merged['outflow_m3s']-q.mean())<max(.001*mean,1.)
    speeds=nav['through_water_trial_km_h']
    floor=nav['upstream_target_trial_km_h']
    # Falling within this stress case requires only that the particular arm's
    # flow is no greater than the historical total. We never copy that total
    # into each arm as a production discharge or sum the rows at confluences.
    by={}
    for name,v in nav['controls'].items():
        if not (name.startswith('north') or name.startswith('shore')):
            continue
        with np.load(store/v['file']) as z:
            response=float(z['lane_m_s_per_m3_s'].max())
        pass_q=(speeds-floor)/(3.6*response)
        stall_q=speeds/(3.6*response)
        assert np.isclose(pass_q,v['at_trial_current_limit_m3s'])
        upstream=speeds-3.6*response*q
        by[name]=dict(trial_target_limit_m3_s=pass_q,zero_progress_limit_m3_s=stall_q,
                      share_of_peak_total_at_trial_target=pass_q/float(q.max()),
                      share_of_peak_total_at_zero_progress=stall_q/float(q.max()),
                      full_total_trial_phases_meeting_target=int((upstream>=floor).sum()),
                      full_total_trial_phases_positive=int((upstream>0).sum()),
                      upstream_at_full_peak_km_h=float(upstream.min()))
    r=dict(status='PASS',model='All historic northern outflow hypothetically concentrated through each single reach in turn. Each row is a separate stress calculation. Reach discharges in present terrain remain unresolved.',
           original_exit_native_yx=list(outlet),original_annual_outflow_m3s=mean,original_phase_outflow_m3s=q.tolist(),
           source_archive=file_identity(asset),historical_reservoir_share_of_each_current_lake=share,
           current_lake_count=3, controls=by,peak_total_m3s=float(q.max()),minimum_total_m3s=float(q.min()),
           registry_sha256=declared.record()['registry_sha256'],source_control='restart/inland/cargo-operating-controls-v1.json',
           northern_discharge_assigned=False)
    p=args.work/'stress.json'
    save(p,r)
    dest='restart/inland/northern-cargo-flow-sensitivity-v1.json'
    release=publish_files(store,'northern-cargo-flow-sensitivity-v1',{dest:p},
            dict(index=dest,annual_historical_aggregate_m3s=mean,peak_historical_aggregate_m3s=float(q.max()),
                 controls=r['source_control'],modern_flow_assigned=False),policy,args.work)
    save(args.out/'STRESS.json',dict(**r,release=release))


if __name__=='__main__':
    dispatch(main)
