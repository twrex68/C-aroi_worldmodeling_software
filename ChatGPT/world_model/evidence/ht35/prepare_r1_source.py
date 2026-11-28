"""Bind regional ground and the true existing fjord-water shore to the native hill catchment."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import plains_height_m
from world_model.evidence.hm33.survey import global_coast
from world_model.evidence.ro28.region import sphere,km
from world_model.evidence.wa33.common import dispatch,write
from world_model.lp_district_window import INPUTS
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import FJORD,checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    bank=HERE/'bank_r1/out/FACES.npz';bankref=load_json(bank.with_name('BANK.json'));assert file_identity(bank)==bankref['payload']
    with np.load(bank) as f:
        coords=f['coords'];prior=f['prior'];dry=f['ordinary_open'];box=f['bbox'];h,w=map(int,f['subdivision'])
        lat,lon,dy,dx=map(float,[f['lat'],f['lon'],f['dy'],f['dx']])
    contact=HERE/'geo_r3/out/CONTACT.npz';geo=load_json(contact.with_name('GEOGRAPHY.json'));assert file_identity(contact)==geo['payload']
    with np.load(contact) as f:signed=f['signed'];rough=f['rough'];geology=f['geology'];outer=f['outer_distance'];step=f['step_km'];course=f['course'];held=f['fjord_throat_guard']|f['existing_fine_contact']
    receiver=load_json(HERE/'choose_r2/out/RECEIVER.json')['selected'];p=np.array(receiver['native']);local=p-box[:2]
    assert not dry[tuple(local)] and not (held&dry).any()
    terminal=np.zeros(dry.shape,bool);terminal[tuple(local)]=True
    receipt=coords.tolist().index(p.tolist());water=prior[receipt];wet=np.isfinite(water[1])
    assert np.all(water[1][wet]==0.) and np.all(water[0][wet]<0.)
    assert np.sum(signed)==1812 and np.all(dry[signed])
    declared.require_inside('lp',box.tolist(),root=root)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);tr=NativeTransform.from_json(root/TRANSFORM)
    part=root/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    with np.load(part) as f: ocean=(f['cls']<=1)&(f['lake_id']==0)
    labs,_=nd.label(ocean);ocean=labs==np.bincount(labs.ravel())[1:].argmax()+1;del labs
    y,x=np.indices(dry.shape);y+=box[0];x+=box[1];global_edge=global_coast(ocean)
    shore=km(cKDTree(sphere(tr,*global_edge.T)).query(sphere(tr,y,x))[0])
    base=plains_height_m(shore)*np.clip(shore/90.,0.,1.)
    reference=HERE.parent/'hm33/survey_r1/out/22-53.npz'
    with np.load(reference) as f:
        at=np.argwhere(signed)+box[:2]-f['bbox'][:2];np.testing.assert_allclose(base[signed],f['base'][tuple(at.T)],atol=1.e-7)
    hills=np.exp(-np.square(outer/4.8)).astype(float)
    rsh=nd.gaussian_filter((rough>0).astype(float),(1.5/step[0],1.5/step[1]))
    ice=nd.gaussian_filter((geology==FJORD).astype(float),(1.1/step[0],1.1/step[1]))
    # Native shore distance is supplemented with the new receiving fjord. The true bank
    # is placed with its exact fine mask in route.py.
    fjdist=np.hypot((y-receiver['recipient'][0])*step[0],(x-receiver['recipient'][1])*step[1])
    eff_shore=np.minimum(shore,fjdist)
    output=args.out/'GEOGRAPHY.npz'
    np.savez_compressed(output,bbox=box,dry=dry,marine=terminal,signed=signed,hill_share=hills,rough_share=rsh,ice_share=ice,background=base,
        coast_km=eff_shore,step_km=step,terminal_prior=water,subdivision=[h,w],lat=lat,lon=lon,dy=dy,dx=dx,course=course)
    write(args.out/'GEOGRAPHY.json',dict(status='PASS',geography=file_identity(output),reachable_regular_native=int(dry.sum()),terminal_native=p.tolist(),
          earlier_wet_fine=int(wet.sum()),signed=int(signed.sum()),signed_base_range_m=[float(base[signed].min()),float(base[signed].max())],rough_native=int((dry&(rough>0)).sum()),
          fjord_terrestrial_native=int((dry&(geology==FJORD)).sum()),registered_fjord_guards_touched_by_new_regular_native=0,recipient=receiver,
          omitted_mountain_and_foothill_source_cells=geo['excluded_native'],stage_source=bankref['source']))
if __name__=='__main__':dispatch(main)
