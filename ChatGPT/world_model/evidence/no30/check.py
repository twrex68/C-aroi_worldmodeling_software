"""Reopen the retained northern shelf on the native shoreline and check its entire closing cross section."""
import numpy as np
from scipy.ndimage import label
from scipy.spatial import cKDTree
from common import HERE,cli,save,inputs
from world_model.safe_io import load_json,file_identity

def run(work,out):
    data,store,tf,meta,src,old,options,flanks=inputs()
    info=load_json(HERE/'build_r1/out/BUILD.json')
    manifest=load_json(store/info['release']['manifest'])
    for path,expected in manifest['files'].items():
        assert file_identity(store/path)==expected
    with np.load(store/info['terrain']) as z,np.load(HERE/'census_r1/out/COAST.npz') as coast,np.load(HERE/'guards_r1/out/GUARD.npz') as guard:
        a,c,bed,new=z['along_m'],z['across_m'],z['bed_m'],z['new']
        x,y=np.meshgrid(a,c);j=int(np.where(a==22500)[0].item())
        face=np.isfinite(coast['legacy_bed'][:,j])
        assert face.sum()==31
        np.testing.assert_array_equal(bed[:,j],coast['legacy_bed'][:,j])
        assert np.all(new <= (coast['wet'] & guard['free']))
        assert np.all(z['stage_m'][new]==0) and np.all(bed[new]<0)
        path=z['route_xy_m'];dist=z['route_station_m']
        route=cKDTree(np.column_stack([x[new],y[new]]))
        delta,nearest=route.query(path)
        use=(dist>=1000)&(dist<=34000)
        assert delta[use].max()<400.,float(delta[use].max())
        zz=bed[new][nearest];rel=z['scour_m'][new][nearest]
        assert rel[(dist>2500)&(dist<9500)].max()>19
        tail=(z['station_m']>=33000)&new
        assert tail.any() and np.array_equal(bed[tail],z['shelf_reference_m'][tail])
        comps,_=label(np.isfinite(bed),np.ones((3,3),int))
        main=np.unique(comps[:,j][face]);assert len(main)==1
        assert np.all(comps[new]==main.item())
        assert src['bed_m'][src['axis'][:,src['along_m']==0].ravel(),np.where(src['along_m']==0)[0][0]].min()==-170
        k=np.flatnonzero(dist>=33000)[0]
        nat=path[k]@np.linalg.inv(meta['native_to_along_across_m'])+meta['face_native_yx']
        lat,lon=tf.latlon(*nat)
        save(out/'VERIFIED.json',dict(status='PASS',installed=info['terrain'],restart=info['index'],new_cells=int(new.sum()),
                face_controls=int(face.sum()),connected_to_face=True,stage_m=0,sill_m=-170,
                zero_scour_cells=int(tail.sum()),fade_completion_km_from_original_sill=55.5,
                zero_scour_lat=float(lat),zero_scour_lon=float(lon),terminal_axis_bed_m=float(zz[k]),
                nearest_bed_on_axis_max_m=float(delta[use].max())))

if __name__=='__main__':cli(run)
