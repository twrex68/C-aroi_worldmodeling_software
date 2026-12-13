"""Grade all mapped northeastern drain edges and both marked divergent outlets on the signed lake datum."""
import argparse
import json
import os
import traceback
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km
from world_model import lake_divergence as valleys
from world_model.lp_channel_stage_profiles import sample_receiver
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
EV=HERE.parent
POLICY=EV/'rg28/EXTERNAL_RETENTION.json'

def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(POLICY)['destination'])
    sig=load_json(store/'releases/24-74-absolute-water-001.json')
    source='water/24-74/absolute-channel-network.npz'
    assert file_identity(store/source)==sig['files'][source] and file_identity(data/TRANSFORM)['sha256']==TRANSFORM_SHA
    tr=NativeTransform.from_json(data/TRANSFORM)
    head=sig['summary']['lake_stage_m']
    with np.load(store/source) as f:
        origins=f['native_yx'];receivers=f['receiver_yx'];water=f['water_surface_m'];marine=set(map(tuple,f['marine_contacts_yx']))
    h=dict(zip(map(tuple,origins),water))
    chunks=[];lengths=[]; coastal_edges=0
    for p,q,z in zip(origins,receivers,water,strict=True):
        a,b=tr.latlon(*p),tr.latlon(*q)
        terminal=tuple(q) in marine
        down=0. if terminal else h[tuple(q)]
        # On an outlet edge, marine water begins at the mapped face halfway to the first sea centre.
        if terminal:
            assert np.abs(p-q).sum()==1
            face=tr.latlon(*((p+q)/2))
            fluid=sample_receiver(a,face,1.,0.)
            fluid[:,3]*=z
            coast=sample_receiver(face,b,1.,0.)
            coast[:,0]+=fluid[-1,0]
            coast[:,3]=0.
            curve=np.vstack((fluid,coast[1:]))
            coastal_edges+=1
        else:
            curve=sample_receiver(a,b,1.,0.)
            curve[:,3]=down+(z-down)*curve[:,3]
        curve[0,3]=z;curve[-1,3]=down
        chunks.append(curve);lengths.append(len(curve))
    out.mkdir(parents=True,exist_ok=True)
    dist=out/'all-drawn-receiver-grades-50m.npz'
    np.savez_compressed(dist,source_yx=origins,receiver_yx=receivers,offsets=np.r_[0,np.cumsum(lengths)],
                        stations=np.concatenate(chunks))
    source_graph=EV/'ms27/network_r2/out/MEGA_RIVERS.json'
    graph=load_json(source_graph)
    case=graph['divergent_lakes'][0]
    lines=valleys.branches(graph,case['water_body'])
    box=valleys.native_box(lines,graph['native_shape'])
    land,partition,_=valleys.land_footprint('lp',data,graph,box)
    routes,contacts=valleys.shore_routes(lines,land,box)
    signed=[];parts=[];marks=[]
    for route,contact in zip(routes,contacts,strict=True):
        line=route.astype('float64')+box[:2]
        # A fixed lake or sea extends to the wet/dry face. Keep all other authored bearings between those faces.
        for anchor,inner in ((0,1),(-1,-2)):
            assert np.abs(line[anchor]-line[inner]).sum()==1
            line[anchor]=(line[anchor]+line[inner])/2
        lat,lon=tr.latlon(*line.T)
        positions=np.array([lat,lon]).T
        s=np.r_[0.,np.cumsum(1000*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:]))]
        chunks=[]
        for i,(a,b) in enumerate(zip(positions,positions[1:])):
            segment=sample_receiver(a,b,1.,0.)
            segment[:,0]+=s[i]
            if i:segment=segment[1:]
            chunks.append(segment)
        fine=np.concatenate(chunks)
        fine[:,3]=head*(1-fine[:,0]/s[-1]);fine[0,3]=head;fine[-1,3]=0.
        signed.append(fine);parts.append(len(fine))
        marks.append(dict(contacts=contact,shore_to_shore_km=float(s[-1]/1000),stations=len(fine),
                          first_yx=line[0].tolist(),last_yx=line[-1].tolist()))
    marked=out/'both-marked-outlet-grades-50m.npz'
    np.savez_compressed(marked,stations=np.concatenate(signed),offsets=np.r_[0,np.cumsum(parts)])
    proof=dict(registry=declared.record()['registry_sha256'],datum=sig['summary']['regional_datum_sha256'],lake_stage_m=head,
               drawn_receiver_edges=len(origins),graded_stream_station_records=sum(lengths),edges_entering_sea=coastal_edges,
               outlet_grades=marks,marked_graph=file_identity(source_graph),original_partition_sha256=partition,
               files={p.name:file_identity(p) for p in (dist,marked)},columns=['chainage_m','latitude_deg','longitude_deg','water_surface_m'],
               scope='Water-grade controls for the drawn drainage and the two distinct authored courses. Use the installed bed and stage raster within its 24/74 footprint. The marked terrain guides preserve mapped bearings; final local bends and beds follow the district build.')
    (out/'GRADES.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
