"""Observe the exact frozen producer; never change a request or constraint."""
import argparse,hashlib,json,traceback
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    import l3_plains_stage_v147 as producer
    from world_model import drainage_contracts as dc
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    from diagnostics import route_stats,run_lengths,witness_stats
    B=D.parent/'bf14/baseline_r1/out';S=D.parent/'cg14/probe_r3/out'
    config=read(B/'CONFIG.json');source=read(S/'REPORT.json')
    for rel,digest in source['code'].items():assert sha(a.root/rel)==digest,rel
    assert sha(B/'INPUTS.npz')==config['inputs_sha256'] and sha(S/'FIELDS.npz')==source['fields_sha256']
    with np.load(S/'FIELDS.npz',allow_pickle=False) as f:stored={k:f[k] for k in f.files}
    base,authored,context,ports,support=[stored[k] for k in ('baseline_m','authored_fixed','context_fixed','outlets','measurement_mask')]
    fixed=authored|context;shape=base.shape;h,w=shape;n=base.size
    chart,geom=producer.district_latlon_geometry(config['frame'],shape)
    tape=producer.smoothstep(np.clip(producer.district_control_distance(authored,context,config['frame'])/config['taper_m'],0,1))
    fields={};stages={};projections=[];dissections=[];solver_calls=[];last_nearest={};networks=[]
    project0,solve0,network0,dissect0,nearest0=(dc.project_requested,dc._least_squares_forest,producer.network,producer.dissect_metric,producer.district_nearest_metric)
    def solve(*args):
        result=solve0(*args)
        solver_calls.append(dict(receiver=args[3].copy(),order=args[4].copy(),drops=args[5].copy(),continuous=result[0].copy(),merges=int(result[1])))
        return result
    def project(origin,desired,locked,outlets,geometry,**kw):
        begin=len(solver_calls);result=project0(origin,desired,locked,outlets,geometry,**kw)
        name='init' if not projections else 'cut';height,lo,hi,receiver,drops,meta=result
        target=np.asarray(desired,dtype=np.float32).copy();target[locked]=origin[locked]
        down=np.broadcast_to(kw['down_m'],shape);up=np.broadcast_to(kw['up_m'],shape)
        pl,ph=dc._rounded_interval(origin.ravel().astype(float)-down.ravel(),origin.ravel().astype(float)+up.ravel())
        pl[locked.ravel()]=ph[locked.ravel()]=origin.ravel()[locked.ravel()]
        error=meta['error_bracket_m'][1]
        el,eh=dc._rounded_interval(np.maximum(pl.astype(float),target.ravel().astype(float)-error),np.minimum(ph.astype(float),target.ravel().astype(float)+error))
        physical=np.clip(target,pl.reshape(shape),ph.reshape(shape));errorclip=np.clip(target,el.reshape(shape),eh.reshape(shape))
        selected=np.clip(target,lo,hi)
        chosen=[v for v in solver_calls[begin:] if np.array_equal(v['receiver'],receiver)]
        continuous=height.astype(float).ravel() if meta.get('guidance_pointwise_squared_error_bound_attained') else chosen[-1]['continuous']
        order=np.argsort(-height.ravel(),kind='stable') if not chosen else chosen[-1]['order']
        offset=np.zeros(n)
        for node in order[::-1]:
            if receiver[node]>=0:offset[node]=offset[receiver[node]]+drops[node]
        fields.update({name+'_'+k:v for k,v in dict(target=target,physical_lower=pl.reshape(shape),physical_upper=ph.reshape(shape),
            error_lower=el.reshape(shape),error_upper=eh.reshape(shape),selected_lower=lo,selected_upper=hi,continuous=continuous.reshape(shape),
            reduced_height=(continuous-offset).reshape(shape),receiver=receiver.reshape(shape),drop=drops.reshape(shape)).items()})
        for suffix,field in [('request',target),('physical_clip',physical),('error_clip',errorclip),('interval_clip',selected),('realized',height)]:stages[name+'_'+suffix]=field.copy()
        projections.append(dict(name=name,metadata=meta,changed_by_physical_clip=int(np.count_nonzero(physical!=target)),
            changed_by_error_clip=int(np.count_nonzero(errorclip!=physical)),changed_by_interval_clip=int(np.count_nonzero(selected!=errorclip)),
            changed_by_selection=int(np.count_nonzero(height!=selected)),solver_calls=len(solver_calls)-begin))
        return result
    def network(z,*args):
        result=network0(z,*args)
        k=len(networks)+1;filled=np.asarray(result[0]).reshape(shape)
        fields.update({f'pass{k}_network_'+key:v for key,v in dict(filled=filled,receiver=np.asarray(result[1]).reshape(shape),area=result[3]).items()})
        networks.append(dict(pass_id=k,raised_cells=int(np.count_nonzero(filled>z)),maximum_raise_m=float(np.max(filled-z))))
        return result
    def nearest(*args):
        result=nearest0(*args);last_nearest['value']=result;return result
    def dissect(z,z_orig,acc,recv,depth,width,floor_frac,threshold,dshare,wshare,protect,land_floor,amplitude,**kw):
        actual,channel,maxcut=dissect0(z,z_orig,acc,recv,depth,width,floor_frac,threshold,dshare,wshare,protect,land_floor,amplitude,**kw)
        k=len(dissections)+1;dist,(iy,ix)=last_nearest['value'];rel=acc/threshold
        nominal=depth*amplitude*dshare*np.clip(rel**.35,0,1)
        widths=np.maximum(kw['minimum_width_m'],width*wshare*np.clip(rel,1,64)**.25)
        t=np.clip(dist/np.maximum(widths[iy,ix],1e-6),0,1);ff=floor_frac[iy,ix]
        profile=np.where(t<ff,1.,((1.-t)/np.maximum(1.-ff,1e-6))**1.6)
        cut=np.where(dist<=widths[iy,ix],nominal[iy,ix]*profile,0.);cut[protect]=0.
        raw=z.astype(float)-cut
        rr=recv.reshape(shape);valid=rr>=0
        rz=np.where(valid.ravel(),raw.ravel()[np.clip(rr.ravel(),0,n-1)],-1e9)
        limit=np.minimum(rz-.1,z.ravel().astype(float)).reshape(shape)
        changed=(~protect)&(raw<limit)&(cut>0)
        limited=raw.copy();limited[changed]=limit[changed]
        assert not land_floor.any() and np.array_equal(np.minimum(limited,z_orig.astype(float)+1e-6).astype(np.float32),actual)
        spent=np.minimum((.40 if k==1 else .55)*config['targets']['relief_1km_mw_m'],config['construction']['max_cut_m'])*tape
        capped=np.maximum(actual,(stored['initial_m'].astype(float)-spent).astype(np.float32));capped[fixed]=base[fixed]
        fields.update({f'pass{k}_'+key:v for key,v in dict(input=z.copy(),channel=channel,depth=depth,nominal=nominal,width=widths,
            distance=dist,nearest_y=iy,nearest_x=ix,raw_cut=cut,limiter_changed=changed,receiver=rr.copy(),cumulative_budget=spent).items()})
        stages.update({f'pass{k}_raw_cut':raw,f'pass{k}_receiver_limited':actual.copy(),f'pass{k}_capped':capped})
        ids=np.flatnonzero(valid);parents=rr.ravel()[ids]
        signs={}
        for label,value in [('before',raw),('after',actual)]:
            fall=value.ravel()[ids].astype(float)-value.ravel()[parents]
            signs[label]=dict(uphill=int(np.sum(fall<0)),flat=int(np.sum(fall==0)),downhill=int(np.sum(fall>0)))
        dissections.append(dict(pass_id=k,threshold_km2=threshold,channel_cells=int(channel.sum()),
            channel_nominal_depth_saturated=int(np.count_nonzero(channel&(nominal==depth))),
            limiter_changed_cells=int(changed.sum()),limiter_maximum_height_raise_m=float(np.max(limited-raw)),
            cumulative_cap_changed_cells=int(np.count_nonzero(capped!=actual)),receiver_edge_signs=signs,
            depth_on_untapered_channels_m=np.unique(depth[channel&(tape==1)]).tolist()))
        return actual,channel,maxcut
    with patch.object(dc,'project_requested',side_effect=project),patch.object(dc,'_least_squares_forest',side_effect=solve),patch.object(producer,'network',side_effect=network),patch.object(producer,'dissect_metric',side_effect=dissect),patch.object(producer,'district_nearest_metric',side_effect=nearest):
        final,replayed,generation=producer.carve_reference_district_feasible(base,authored,context,ports,config['targets'],seed=config['seed'],
            enabled=True,metric_frame=config['frame'],taper_m=config['taper_m'],construction=config['construction'])
    replay=dict(baseline_m=base,height_m=final,measurement_mask=support,authored_fixed=authored,context_fixed=context,outlets=ports,**replayed)
    assert set(replay)==set(stored) and len(replay)==22
    matches={key:bool(np.array_equal(replay[key],stored[key])) for key in stored};assert all(matches.values())
    assert generation==source['generation'] and len(networks)==len(dissections)==len(projections)==2
    assert np.array_equal(stages['pass1_capped'],fields['pass2_input']) and np.array_equal(stages['pass2_capped'],stored['requested_carved_m'])
    stages={'baseline':base,**stages};measurements={};routes={};slopes={};gradients={}
    inner=support.copy();inner[:]=False
    inner[1:-1,1:-1]=np.logical_and.reduce([support[1+dy:h-1+dy,1+dx:w-1+dx] for dy in (-1,0,1) for dx in (-1,0,1)])
    for name,field in stages.items():
        m=generated_metric_summary(field,support,config['frame']);stats,r=route_stats(field,ports,support,geom)
        gy,gx=np.gradient(field.astype(float));gy/=geom['gyy']*1000.;gx/=geom['gxx']*1000.
        slope=np.degrees(np.arctan(np.hypot(gy,gx)));gradients[name]=(gy,gx);slopes[name]=slope
        measurements[name]=dict(measurements=m,morphology=assess_generated_morphology(m['metrics'],config['ranges'],complete_support=m['complete_contributor_support']),raw_routes=stats,
            mean_squared_gradient=float(np.mean((gy*gy+gx*gx)[inner])))
        routes[name]=r;fields[name+'_raw_receiver']=r
    transitions=[]
    chains=[['init_request','init_physical_clip','init_error_clip','init_interval_clip','init_realized'],
        ['init_realized','pass1_raw_cut','pass1_receiver_limited','pass1_capped','pass2_raw_cut','pass2_receiver_limited','pass2_capped','cut_realized']]
    for chain in chains:
        for before,after in zip(chain,chain[1:]):
            gy,gx=gradients[before];ay,ax=gradients[after];dy,dx=ay-gy,ax-gx
            e0=float(np.mean((gy*gy+gx*gx)[inner]));e1=float(np.mean((ay*ay+ax*ax)[inner]))
            cross=float(2*np.mean((gy*dy+gx*dx)[inner]));change=float(np.mean((dy*dy+dx*dx)[inner]))
            assert np.isclose(e1-e0,cross+change,rtol=1e-10,atol=1e-16)
            transitions.append(dict(before=before,after=after,cells=int(inner.sum()),mean_gradient_energy_before=e0,mean_gradient_energy_after=e1,
                paired_cross_term=cross,change_energy=change,slope_decreased=int(np.sum((slopes[after]<slopes[before])&inner)),
                entered_below_original_p50_lower=int(np.sum(inner&(slopes[before]>=config['ranges']['slope_p50_deg'][0])&(slopes[after]<config['ranges']['slope_p50_deg'][0])))))
    witnesses={}
    for prefix,origin,height in [('init',base,stages['init_realized']),('cut',stages['init_realized'],final)]:
        r=fields[prefix+'_receiver'].ravel();ids=np.flatnonzero(support.ravel()&(r>=0));ids=ids[support.ravel()[r[ids]]];parent=r[ids]
        slack=height.ravel()[ids].astype(float)-height.ravel()[parent]-fields[prefix+'_drop'].ravel()[ids]
        ulp=np.abs(np.spacing(height.ravel()[ids])).astype(float)+np.abs(np.spacing(height.ravel()[parent])).astype(float)
        tight=(slack>=0)&(slack<=ulp);tightmask=np.zeros(n,bool);tightmask[ids]=tight
        graph=coo_matrix((np.ones(int(tight.sum()),bool),(ids[tight],parent[tight])),shape=(n,n)).tocsr()
        _,labels=connected_components(graph,directed=False);sizes=np.bincount(labels);largest=np.argsort(sizes)[-5:][::-1]
        groups=[]
        for label in largest:
            members=np.flatnonzero(labels==label);yy,xx=np.divmod(members,w)
            reduced=fields[prefix+'_reduced_height'].ravel()[members]
            groups.append(dict(cells=len(members),row_span=int(np.ptp(yy)),column_span=int(np.ptp(xx)),north_span_m=float(np.ptp(yy)*geom['gyy'][0,0]*1000.),
                east_span_m=float(np.ptp(xx)*np.mean(geom['gxx'][yy,xx])*1000.),reduced_height_span_m=float(np.ptp(reduced))))
        fields[prefix+'_near_binding']=tightmask.reshape(shape)
        witnesses[prefix]=dict(stats=witness_stats(origin,height,r.reshape(shape),fields[prefix+'_drop'],support,geom),
            slack_quantiles_m=np.quantile(slack,[0,.5,.9,.99,1]).tolist(),tight_components_ge2=int(np.sum(sizes>=2)),largest_tight_components=groups)
    # Classify final long raw edges by WHEN their receiver first became the
    # final receiver and then stayed unchanged. This avoids double counting.
    r=routes['cut_realized'].ravel();length=run_lengths(r,support.ravel(),geom['gyy'].ravel(),geom['gxx'].ravel(),h,w)
    # Use the prior frozen v146 p99 for a common diagnostic comparison only.
    prior=read(B/'REPORT.json');threshold=prior['diagnostics']['phases']['final']['raw_routes']['run_length_m']['0.99']
    longmask=(length>=threshold)&support.ravel()&(r>=0)
    sequence=['init_realized','pass1_raw_cut','pass1_receiver_limited','pass1_capped','pass2_raw_cut','pass2_receiver_limited','pass2_capped','cut_realized']
    stable=np.ones(n,bool);entry=np.full(n,-1,np.int8)
    for index in range(len(sequence)-1,-1,-1):
        stable&=routes[sequence[index]].ravel()==r;entry[stable]=index
    ids=np.flatnonzero(longmask);parents=r[ids];cut=stages['init_realized'].ravel().astype(float)-final.ravel()
    initial_r=routes['init_realized'].ravel();equalcut=cut[ids]==cut[parents]
    edge_len=np.hypot((parents//w-ids//w)*geom['gyy'].ravel()[ids],(parents%w-ids%w)*geom['gxx'].ravel()[ids])*1000.
    long_report=dict(threshold_m=threshold,start_cells=len(ids),final_receiver_already_initial=int(np.sum(initial_r[ids]==r[ids])),
        equal_cut_edges=int(equalcut.sum()),equal_cut_and_initial_receiver=int(np.sum(equalcut&(initial_r[ids]==r[ids]))),
        both_endpoints_zero_cut=int(np.sum((cut[ids]==0)&(cut[parents]==0))),
        stable_entry_counts={name:int(np.sum(entry[ids]==i)) for i,name in enumerate(sequence)},
        stable_entry_edge_length_m={name:float(edge_len[entry[ids]==i].sum()) for i,name in enumerate(sequence)},
        initial_near_binding=int(fields['init_near_binding'].ravel()[ids].sum()),final_near_binding=int(fields['cut_near_binding'].ravel()[ids].sum()),
        initial_witness_agreement=int(np.sum(fields['init_receiver'].ravel()[ids]==r[ids])),final_witness_agreement=int(np.sum(fields['cut_receiver'].ravel()[ids]==r[ids])))
    fields.update(long_start_mask=longmask.reshape(shape),stable_entry=entry.reshape(shape),final_run_length_m=length.reshape(shape),taper=tape)
    fields.update({name+'_height':field for name,field in stages.items()})
    np.savez_compressed(a.out/'ARRAYS.npz',**fields)
    for rel,digest in source['code'].items():assert sha(a.root/rel)==digest,rel
    save(a.out/'REPORT.json',dict(passed=True,source_report_sha256=sha(S/'REPORT.json'),source_fields_sha256=sha(S/'FIELDS.npz'),config_sha256=sha(B/'CONFIG.json'),
        code=source['code'],replay_fields_exact=matches,replay_report_exact=True,arrays_sha256=sha(a.out/'ARRAYS.npz'),measurements=measurements,
        projections=projections,dissections=dissections,networks=networks,transitions=transitions,witnesses=witnesses,long_paths=long_report,
        ranges=config['ranges'],scientific_acceptance=False,production_code_changed=False,new_terrain_attempt=False,
        limits=['Intermediate diagnostic fields may violate drainage constraints and are not terrain candidates.',
                'Quantile differences are not additive attribution; paired gradient energy identity is reported separately.',
                'Fixed-forest smoothing is not proof that all physically feasible forests must smooth the request.']))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
