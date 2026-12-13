"""Independent geographic readback and relief-support overlay on the complete R12-2 ring."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import RADIUS_KM, gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import RF, INPUTS, grid_window
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
GEO=RF+'glacial_overlay_20260920_v1/'
GLACIAL='e8b9abf34254014685596a35e00bdc42e2e570f96bd05c4de3e0f0372a7de907'
G_META='bdb72ec0005258e614b9ca4edde71e3a6b2fccaa02e2f44e006abb7adf5c152d'
TRANSFORM=RF+'c1/refit_drymatched_20260918/lp/candidate_transform.json'
SOURCE='300db937f3114d4ea60610336d5af6eb7d0f3496e9a6de3112538fdae94b6cc9'


def xyz(tr,y,x):
    p,l=np.radians(tr.latlon(y,x))
    return np.stack([np.cos(p)*np.cos(l),np.cos(p)*np.sin(l),np.sin(p)],axis=-1)


def run(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    packet=HERE/'controls_r1/out/RING_CONTROLS.npz'
    checked_sha(packet,SOURCE)
    check=load_json(HERE/'controls_r1/out/CHECK.json')
    cls_path=data/INPUTS['partition'][0]
    checked_sha(cls_path,INPUTS['partition'][1])
    tr_path=data/TRANSFORM
    checked_sha(tr_path,'c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d')
    tr=NativeTransform.from_json(tr_path)
    with np.load(packet,allow_pickle=False) as ar:
        native=ar['native_yx']
        y,x=native.T
        area=ar['area_km2']
        distances=ar['coast_distance_km']
        rough=ar['rough_id']!=0
        screened=ar['mountain_interior']
        assert not np.any(ar['accepted_level_plain']|ar['reserved_level_plain'])
        routes={k:ar[k] for k in ar.files if k.startswith('coast_') and k.endswith('_yx')}
    ring=EV/'lk28/ring_r1/out/RING.npz'
    checked_sha(ring,check['ring_sha256'])
    with np.load(ring,allow_pickle=False) as arch:
        assert np.array_equal(arch['native_yx'],native) and np.array_equal(arch['area_km2'],area)
    top,left=native.min(axis=0)-74
    bottom,right=native.max(axis=0)+75
    box=list(map(int,[top,left,bottom,right]))
    cls=grid_window(cls_path,'cls',box)
    lid=grid_window(cls_path,'lake_id',box)
    py,px=np.indices(cls.shape)
    py+=top
    px+=left
    corners=[(py[0,0],px[0,0]),(py[0,-1],px[0,-1]),(py[-1,0],px[-1,0]),(py[-1,-1],px[-1,-1])]
    assert min(tr.step_km(tr.latlon(a,b)[0])[i] for a,b in corners for i in (0,1))*74>60
    lat,lon=tr.latlon(y,x)
    np.testing.assert_allclose(tr.cell_area_km2(lat),area,rtol=1.e-12,atol=0)
    dry=(cls>=4)&(lid==0)
    lab,_=ndimage.label(dry)
    isolate=~np.isfinite(distances).any(axis=0)
    assert isolate.sum()==1
    iy,ix=map(int,native[isolate][0])
    body=lab==lab[iy-top,ix-left]
    assert body.any() and not any(z.any() for z in (body[0],body[-1],body[:,0],body[:,-1]))
    rim=ndimage.binary_dilation(body)&~body
    wet_types=dict(Counter(map(int,cls[rim])))
    assert not np.any(dry[rim])
    # Recheck the actual path endpoints, signed coastal face and metric by an independent traversal.
    for key,route in routes.items():
        n=int(key.split('_')[1])-1
        my,mx=check['fixed_coast_bearings'][n]['mouth_yx']
        assert np.abs(route[-1]-[my,mx]).sum()==1 and np.all(np.abs(np.diff(route,axis=0)).sum(axis=1)==1)
        ay,ax=route.min(axis=0)-1
        by,bx=route.max(axis=0)+2
        win=list(map(int,[ay,ax,by,bx]))
        land=grid_window(cls_path,'cls',win)[route[:,0]-ay,route[:,1]-ax]
        waters=grid_window(cls_path,'lake_id',win)[route[:,0]-ay,route[:,1]-ax]
        assert np.all((land>=4)&(waters==0))
        p,l=tr.latlon(route[:,0],route[:,1])
        shorep,shorel=tr.latlon(my,mx)
        length=gc_km(p[:-1],l[:-1],p[1:],l[1:]).sum()+.5*gc_km(p[-1],l[-1],shorep,shorel)
        ri=np.flatnonzero(np.all(native==route[0],axis=1)).item()
        assert np.isclose(length,distances[n,ri],rtol=1.e-12)
    graph=xyz(tr,py,px)
    rr=xyz(tr,y,x)
    alltree=cKDTree(graph.reshape((-1,3)))
    crest=(cls==4)|(cls==5)
    crown=cKDTree(graph[crest])
    lone_hill=(cls==5)|(cls==6)
    relief_tree=cKDTree(graph[lone_hill])
    def inside(tree,km):
        return tree.query_ball_point(rr,2*np.sin(km/(2*RADIUS_KM)),return_length=True).astype(np.int32)
    fraction=inside(crown,30)/inside(alltree,30)
    crest40=inside(crown,40)
    sigma60=inside(relief_tree,60)
    # The author reviewed the native square-stencil implementation. Reproduce its LP radius separately.
    report_path=data/(RF+'downstream_review_20261030_fit_floor_lp_r3/interiors_a_20261030_native_continuation_lp/interiors_report.json')
    report=load_json(report_path)
    assert report['mtn_mask_mode']=='partition cls range|lone' and report['params']['mf_thresh']==.35
    rad=round(report['params']['mf_radius_km']/report['median_land_cell_km'])
    square=ndimage.uniform_filter(crest.astype(np.float32),size=2*rad+1)[y-top,x-left]
    glacial=data/(GEO+'lp_glacial.npz')
    checked_sha(glacial,GLACIAL)
    checked_sha(data/(GEO+'glacial_overlay_v1.json'),G_META)
    with np.load(glacial,allow_pickle=False) as arcs:
        designation=arcs['glacial'][y//96,x//96]
    assert np.isin(designation,[0,1]).all()
    def quantity(mask):
        return dict(cells=int(mask.sum()),area_km2=float(area[mask].sum()))
    forms={}
    for b in check['blocks']:
        by,bx=map(int,b['block'].split('/'))
        sub=(y//96==by)&(x//96==bx)
        forms.setdefault((b['district'],b['district_class']),np.zeros(y.shape,bool))
        forms[b['district'],b['district_class']]|=sub
    assert np.all(sum(s.astype(int) for s in forms.values())==1)
    groups={}
    for (district,form),mask in forms.items():
        groups[district]=dict(class_id=form,total=quantity(mask),glacial_overlay=quantity(mask&(designation!=0)),
            rough_LP2=quantity(mask&rough),native_floor_extent=quantity(mask&(square>=.35)),
            within_40_km_of_mapped_crest=quantity(mask&(crest40>0)))
    frac=square>=.35
    round_extent=fraction>=.35
    np.savez_compressed(out/'RELIEF_CONTROLS.npz',native_yx=native,r124_native_square_share=square,
        r124_geodesic_30km_check_share=fraction,r123_40km_mapped_range_lone_count=crest40,
        r102_60km_mapped_lone_hill_count=sigma60,r33_glacial_overlay=designation.astype(bool),
        r8_polar_relief_reduction_fraction=np.clip(.15*(lat-55)/29.9,0,.15),
        lake_islet_native_yx=np.argwhere(body)+[top,left])
    summary=dict(status='PASS',packet_sha256=SOURCE,relief_packet=file_identity(out/'RELIEF_CONTROLS.npz'),
        native_yx_lat_range=list(map(float,[lat.min(),lat.max()])),districts=groups,r124_canonical_radius_cells=rad,
        r124_square_shape_core=quantity(frac),r124_geodesic_30km_sensitivity=quantity(round_extent),
        r124_conservative_screen=quantity(screened),r124_overlap_square_and_disk=quantity(frac&round_extent),
        r124_source_parameters_sha256=file_identity(report_path)['sha256'],r124_source_parameters_path=str(report_path.relative_to(data)),
        r123_40km_range_lone_support_on_square=quantity(frac&(crest40>0)),
        r102_60km_lone_hill_support_on_LP2=quantity(rough&(sigma60>0)),
        r102_LP2_native_neighbours_60km_range=[int(sigma60[rough].min()),int(sigma60[rough].max())],
        isolated_component=dict(sample_yx=[iy,ix],area_km2=float(area[isolate].sum()),dry_cells=int(body.sum()),
                                surrounding_native_classes=wet_types,surrounding_lake_ids=np.unique(lid[rim]).tolist()),
        cold_relief_percent_range=[float(np.clip(15*(v-55)/29.9,0,15)) for v in (lat.min(),lat.max())],
        witness_traversals=len(routes),native_glacial_overlay_sha256=GLACIAL,
        complete_independent_plain_elevations=0,complete_ring_mean_m=None)
    (out/'CHECK.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
