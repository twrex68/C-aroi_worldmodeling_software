"""Audit historical native drainage and the admissible geographic elevations at the actual 22/53 exits."""
import os
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import dispatch,write,POLICY
from world_model.lp_district_window import INPUTS
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
HERE=Path(__file__).resolve().parent;EV=HERE.parent

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    data=root/'v3_new_world/modeling/intermediates/rf1';source=data/'l8_routing_20260924_v16_p2d_lp/lp_l8.npz'
    checked_sha(source,'6350492c902245bd2c2a49e3b1d1759dbbc209d6f1a7c082e1cd9fe2553e3db2')
    with np.load(source) as f:receiver=f['rcv'].ravel();category=f['dest_kind'];reservoir=f['reservoir']
    with np.load(EV/'hm33/survey_r1/out/22-53.npz') as f:site=np.argwhere(f['patch'])+f['bbox'][:2]
    part=root/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    with np.load(part) as f:cls=f['cls'];lakes=f['lake_id']
    height=np.load(data/'heights_v16_20260923_v12/lp_elev_v16.npy',mmap_mode='r')
    signed_legacy=height[tuple(site.T)]
    w=category.shape[1];out={};groups={};samples={}
    for coord in site:
        flat=int(coord[0]*w+coord[1]);seen=[];p=flat
        while p not in groups:
            if p in seen:raise ValueError('historical route cycle')
            seen.append(p);q=int(receiver[p])
            if q<0 or q==p:break
            p=q
        if p in groups:end=groups[p]
        else:end=p
        for value in seen:groups[value]=end
        out[end]=1+out.get(end,0)
        if end not in samples:samples[end]=seen
    terminals=[]
    for end,number in sorted(out.items(),key=lambda x:-x[1]):
        y,x=divmod(end,w);visited=np.array([divmod(a,w) for a in samples[end]])
        terminals.append(dict(yx=[y,x],starts=number,source_kind=int(category[y,x]),source_reservoir=int(reservoir[y,x]),
                registered_partition_class=int(cls[y,x]),registered_lake_id=int(lakes[y,x]),legacy_z_m=float(height[y,x]),
                legacy_example_steps=len(visited),path_bbox=[*visited.min(axis=0).tolist(),*(visited.max(axis=0)+1).tolist()]))
    with np.load(HERE/'survey_r1/out/ROUTE.npz') as f:route=f['native_yx'];geo=f['geology']
    q=height[tuple(route.T)]
    named=load_json(EV/'bn26/probe_r2/out/GEOMETRY.json')['source_records']['carrand']
    store=Path(load_json(POLICY)['destination'])
    old=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    write(args.out/'ORIGINS.json',dict(status='PASS',starts=len(site),historical_source=file_identity(source),
        historical_sink_counts=terminals,signed_legacy_height_m=np.percentile(signed_legacy,[0,50,100]).tolist(),
        historical_height_along_carrand_route_m=np.percentile(q,[0,50,100]).tolist(),historical_carrand_contact_m=float(q[-1]),
        lake_source=named,registered_stage_m=914.4,mean_plain_basis_m=load_json(HERE/'survey_r1/out/SURVEY.json')['signed_mean_plain_m'],
        geography_only_authority='D-91 original elevations and receivers are diagnostic; production heights follow the current rulings.',
        current_cargo=old['cargo_round_trip'],registry=declared.record()['registry_sha256']))
if __name__=='__main__':dispatch(main)
