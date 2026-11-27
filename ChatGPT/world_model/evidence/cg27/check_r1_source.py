"""Independent native topology, endpoint, source-grade, downstream chain and crop readback."""
import argparse
from collections import Counter
from pathlib import Path
import json
import os
import unittest

import numpy as np
from cearoi_metric_v1 import gc_km
from world_model.lp_drawn_channel_stages import NETWORK_SHA256, SOURCE_RING, SOURCE_RING_SHA256, stage_window, water_levels_from_ring
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.lp_district_window import grid_window,INPUTS
from world_model.safe_io import load_json,file_identity
from cearoi_native_geom_v1 import NativeTransform

HERE=Path(__file__).resolve().parent
BBOX=[2304,7104,2400,7200]
INNER=[2320,7120,2353,7153]


def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    box=(2278,6651,2369,7131)
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    met=load_json(HERE.parent/'mr27/divlow_r1/out/d000/journal/commit-000001.json')['state']
    transform=NativeTransform.from_json(root/met['transform']['path'])
    part=root/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    classes=grid_window(part,'cls',box)
    stages=HERE/'stages_r2/out/STAGES.json'
    s=load_json(stages)
    net=stages.with_name('NETWORK.npz')
    checked_sha(net,NETWORK_SHA256)
    with np.load(net,allow_pickle=False) as a:
        data={k:a[k] for k in a.files}
    xy=data['native_yx'];dest=data['receiver_yx'];coords=[tuple(k) for k in xy]
    ids={k:i for i,k in enumerate(coords)}
    index=lambda xy:tuple((xy-box[:2]).T)
    assert np.all(classes[index(xy)]==3)
    assert np.all(classes[index(data['marine_contacts_yx'])]==0)
    assert np.all(classes[index(data['lake_contacts_yx'])]==2)
    update=xy-dest
    assert (np.max(np.abs(update),axis=1)==1).all()
    diagonal=np.all(update!=0,axis=1)
    assert np.all(classes[index(np.column_stack((xy[diagonal,0],dest[diagonal,1])))]==3)
    assert np.all(classes[index(np.column_stack((dest[diagonal,0],xy[diagonal,1])))]==3)
    sea=set(map(tuple,data['marine_contacts_yx']))
    frac=data['stage_fraction']
    actual=[]
    lengths=1000*gc_km(*transform.latlon(*xy.T),*transform.latlon(*dest.T))
    downstream=np.zeros(len(xy));exitcells={}
    for i in np.argsort(frac):
        target=tuple(dest[i])
        if target in sea:
            assert frac[i]>0
            endpoint=target
        else:
            j=ids[target];assert frac[j]<frac[i] and j in exitcells
            endpoint=exitcells[j]
            downstream[i]=downstream[j]
        downstream[i]+=lengths[i]
        assert endpoint==tuple(data['terminal_ocean_yx'][i])
        exitcells[i]=endpoint
    np.testing.assert_allclose(downstream,data['distance_to_sea_m'],rtol=2.e-15,atol=1.e-10)
    centre=data['centre_course_yx']
    distances=1000*gc_km(*transform.latlon(*centre[:-1].T),*transform.latlon(*centre[1:].T))
    np.testing.assert_allclose(1.-np.r_[0.,np.cumsum(distances)]/distances.sum(),
                               data['centre_fraction'],rtol=0,atol=3.e-14)
    contacts=load_json(HERE.parent/'hc27/contact_r1/out/CONTACTS.json')['contacts']
    def check_crop(crop,rows):
        field=stage_window(crop)
        faces=[r for r in contacts if not r['outlet'] and r['marine_water_stage_m'] is None and
               crop[0]<=r['plain_yx'][0]<crop[2] and crop[1]<=r['plain_yx'][1]<crop[3]]
        count=Counter(tuple(r['contact_yx']) for r in faces)
        assert set(count)=={tuple(r['native_yx']) for r in rows}
        for r in rows:
            k=tuple(r['native_yx']);i=ids[k]
            if crop[0]<=k[0]<crop[2] and crop[1]<=k[1]<crop[3]:
                assert field[k[0]-crop[0],k[1]-crop[1]]==frac[i]
            assert r['stage_fraction']==frac[i] and r['water_m_35']==35*frac[i] and r['water_m_105']==105*frac[i]
        return field,len(faces)
    outer,n=check_crop(BBOX,s['channels']);nested,m=check_crop(INNER,s['nested_channels'])
    np.testing.assert_array_equal(outer[16:49,16:49],nested)
    from world_model.lp_district_window import execute_binding, SCHEMA
    for name,window,expected in [('large',BBOX,outer),('small',INNER,nested)]:
        cache=out/name
        request=dict(schema=SCHEMA,operation='bind',native_bbox=window)
        result=execute_binding(request,root,cache)
        assert result['geography']['northeastern_drawn_drain']['absolute_lake_stage_m'] is None
        commit=load_json(cache/'journal/commit-000001.json')
        with np.load(cache/'journal'/commit['blob']['path'],allow_pickle=False) as dispatch:
            np.testing.assert_array_equal(dispatch['northeastern_drawn_drain_stage_fraction'],expected)
        assert execute_binding(request,root,cache,resume=True)==result
    checked_sha(SOURCE_RING,SOURCE_RING_SHA256)
    with np.load(SOURCE_RING,allow_pickle=False) as ring:
        native=ring['native_yx']
    for head in (35.,105.):
        h=water_levels_from_ring(frac,native[::-1],np.full(len(native),head+35.))
        np.testing.assert_allclose(h,head*frac,rtol=2.e-15)
    from world_model.tests.test_lp_drawn_channel_stages import DrawnChannelWaterTests
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(DrawnChannelWaterTests)
    assert unittest.TextTestRunner().run(suite).wasSuccessful()
    report=dict(status='PASS',water_to_sea=len(exitcells),water_cells_at_openings=len(sea),
                downstream_terminals_used=len(set(exitcells.values())),shore_ring_native_cells=len(native),
                outer_contacts=n,nested_contacts=m,crop_overlap_exact=True,partial_ring_rejected=True,
                centre_course_stations=len(centre),final_absolute_lake_known=False,
                stage_file=file_identity(stages),stage_network=file_identity(net),ring=file_identity(SOURCE_RING),
                production_code=file_identity(HERE.parents[1]/'lp_drawn_channel_stages.py'))
    out.mkdir(parents=True,exist_ok=True)
    (out/'CHECK.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:run(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
