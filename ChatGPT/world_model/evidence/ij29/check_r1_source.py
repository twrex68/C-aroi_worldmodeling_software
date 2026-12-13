"""Reconstruct the combined geography from two separately saved rasters and trace their real interface."""
import argparse
import os
from pathlib import Path
import traceback
import numpy as np
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.district_carver import LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from census import HERE,EV,POLICY,save

def measure(z,f,ranges):
    core=np.ones(z.shape,bool);core[:21]=core[-21:]=False;core[:,:21]=core[:,-21:]=False
    measured=generated_metric_summary(z,core,f)['metrics']
    assert all(low<=measured[k]<=high for k,(low,high) in ranges.items())
    return {k:measured[k] for k in ranges}

def run(out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    build=HERE/'build_r1/out';b=load_json(build/'BUILD.json');source=b['source'];box=b['owner_box']
    declared.require_inside('lp',box,root=root)
    grade=b['grade_m_per_km']/1000;store=Path(load_json(POLICY)['destination'])
    release=store/'releases'/source['release'];assert file_identity(release)==source['release_identity']
    r=load_json(release);packet=store/source['receiver_and_restart']
    assert file_identity(packet)==r['files'][source['receiver_and_restart']]==source['packet_identity']
    assert file_identity(build/'INLAND.npz')==b['packet']
    with np.load(packet) as o:ol,ow,ot,olat,olon=[o[k] for k in ('land_height_m','water_surface_m','receiver','latitude','longitude')]
    with np.load(build/'INLAND.npz') as q:
        zl,zw,lat,lon=[q[k] for k in ('land_height_m','water_surface_m','latitude','longitude')]
        dy_saved,dx_saved=q['receiver_delta_row'],q['receiver_delta_col']
        joined_index=q['receiver_in_join'];seam=q['inherited_edge_m'];terminal=q['marine_destination_in_coast']
    h,w=zl.shape;wo=ol.shape[1];f=b['frame']
    z=np.hstack((np.where(np.isfinite(ol),ol,ow),zl));height,width=z.shape
    assert not np.any(np.isfinite(zw)) and np.isfinite(zl).all() and np.all(zl>0)
    assert np.array_equal(seam,ol[:,-1]) and np.array_equal(lat,olat)
    np.testing.assert_allclose(np.diff(np.r_[olon,lon]),f['dlon_deg'],rtol=0,atol=2e-12)
    np.testing.assert_allclose(lat,f['lat_n']-(.5+np.arange(h))*f['dlat_deg'],rtol=0,atol=2e-12)
    np.testing.assert_allclose(lon,f['lon_w']+(.5+np.arange(w))*f['dlon_deg'],rtol=0,atol=2e-12)
    tr=NativeTransform.from_json(root/TRANSFORM);checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    a,left,c,right=box;ref=tr.latlon(a,left);step=tr.latlon(a+1,left+1)
    y=np.floor((lat-ref[0])/(step[0]-ref[0])+a+.5).astype(int)
    x=np.floor((lon-ref[1])/(step[1]-ref[1])+left+.5).astype(int)
    sy,sx=b['subdivision_yx']
    assert np.array_equal(y,np.repeat(np.arange(a,c),sy)) and np.array_equal(x,np.repeat(np.arange(left,right),sx))
    assert source['native_bbox'][3]==box[1]
    accepted=AcceptedPlains().window(box)[0];assert accepted['accepted_level_plain'].all()
    p=root/INPUTS['partition'][0];checked_sha(p,INPUTS['partition'][1])
    assert (grid_window(p,'cls',box)==12).all() and (grid_window(p,'lake_id',box)==0).all()
    dy=f['dlat_deg']*planet.KM_PER_DEG*1000;dx=f['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(lat))
    assert 0<dy<50.000001 and np.all((dx>0)&(dx<=50.000001))
    base=(ol[:,-1,None]+np.arange(1,w+1)[None,:]*dx[:,None]*grade).astype(np.float32)
    assert np.array_equal(base[:,0],zl[:,0]) and np.array_equal(base[:,-1],zl[:,-1])
    assert np.array_equal(base[[0,-1]],zl[[0,-1]])
    raw=np.pad(z,1,constant_values=np.nan);wet=np.zeros_like(z,bool);wet[:,:wo]=np.isfinite(ow)
    ids=np.arange(z.size).reshape(z.shape)
    best=np.zeros(z.shape);links=ids.copy()
    for v,u in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        diff=z-raw[1+v:1+v+height,1+u:1+u+width]
        slope=diff/np.sqrt((dy*v)**2+(dx[:,None]*u)**2)
        use=~wet&(slope>best);best[use]=slope[use];links[use]=ids[use]+v*width+u
    assert np.all(best[~wet]>0)
    assert np.array_equal(links[:,wo:],joined_index)
    source_save=np.where(wet[:,:wo],ids[:,:wo],ot//wo*width+ot%wo)
    assert np.array_equal(links[:,:wo],source_save)
    receive_y,receive_x=np.divmod(links[:,wo:],width)
    assert np.array_equal(receive_y-np.arange(h)[:,None],dy_saved)
    assert np.array_equal(receive_x-(wo+np.arange(w))[None,:],dx_saved)
    dest=links.ravel()
    for _ in range(z.size.bit_length()):dest=dest[dest]
    assert wet.ravel()[dest].all()
    final=dest.reshape(z.shape)[:,wo:];marine=final//width*wo+final%width
    assert np.array_equal(marine,terminal) and np.all(ow.ravel()[marine]==0)
    # Report the number of fine paths using each coastal edge donor and terminal.
    crossing=receive_x<wo;assert crossing.any() and not crossing[:,1:].any()
    profile=HERE.parents[3]/LEVEL_PLAIN_PROFILE;checked_sha(profile,LEVEL_PLAIN_PROFILE_SHA256)
    doc=load_json(profile);ranges=doc['referee_ranges']
    assert np.max(zl-base)<=2*doc['typical_values']['relief_1km_mw_m']+1e-5
    assert measure(zl,f,ranges)==b['metrics']
    ref_surface=np.column_stack([seam,zl])
    for panel in b['panels']:
        start,stop=panel['columns'];fr=dict(f,W=stop-start+1,lon_w=f['lon_w']+(start-1)*f['dlon_deg'])
        assert np.array_equal(ref_surface[:,stop],base[:,stop-1])
        assert measure(ref_surface[:,start:stop+1],fr,ranges)==panel['measures']
    save(out/'READY.json',dict(status='PASS',build=file_identity(build/'BUILD.json'),packet=b['packet'],
        source_release=source['release_identity'],new_samples=zl.size,distinct_new_area_km2=float(w*dx.sum()*dy/1e6),
        native_bbox=box,interface_samples=h,mapped_dry_edge_crossings=int(crossing.sum()),
        downstream_marine_outlets=len(np.unique(marine)),exact_retained_receiver_samples=ot.size,
        joint_raw_samples=z.size,all_paths_end_at_fixed_marine_stage_m=0,source_geometry_exact=True,
        panel_tests=len(b['panels']),measures=b['metrics'],pitch_m=[float(min(dx.min(),dy)),float(max(dx.max(),dy))]))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
