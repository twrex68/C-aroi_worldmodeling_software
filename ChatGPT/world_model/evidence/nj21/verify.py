"""Independent source-grid and raw-survey readback of both saved nearshore joins."""
import json

import numpy as np
from PIL import Image
from scipy import ndimage
import cearoi_metric_v1 as planet
import cearoi_s12_sheet_geom_v3 as geometry
import cearoi_world_stitch_lib_v1 as tiles

from join import BH,D,ROOT,SH,inventoried,output,read,save


def route_controls():
    controls=read(D.parent/'fq21/native_r2/out/BINDING.json')['sources']
    sink=read(D.parent/'fq21/native_r4/out/CROSSWALK.json')['c2_sources']['sinks']
    for item in (controls['partition'],controls['parent'],sink):
        assert tiles.sha256(ROOT/item['path'])==item['sha256']
    with np.load(ROOT/controls['partition']['path']) as orig:
        cls, lake = orig['cls'],orig['lake_id']
    z=np.load(ROOT/controls['parent']['path'],mmap_mode='r')
    sinks=np.load(ROOT/sink['path'],mmap_mode='r')
    geo=geometry.sheet_geom('lp')
    truth=inventoried(SH,'check_r3/out/ROUTES.json')['results']['Kunis']['witness']
    route=[tuple(truth['native_path_yx'][0])]
    while cls[route[-1]]>=4 and not lake[route[-1]] and not sinks[route[-1]]:
        y,x=route[-1]
        neighbors=[(y+i,x+j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
        d=planet.gc_km(*geo.latlon(y,x),*geo.latlon(*np.array(neighbors).T))
        grades=(float(z[y,x])-z[tuple(np.array(neighbors).T)].astype(float))/d
        assert np.max(grades)>0 and len(route)<=len(truth['native_path_yx'])
        route.append(neighbors[int(np.argmax(grades))])
    path=np.array(route)
    assert np.array_equal(path,truth['native_path_yx']) and np.array_equal(z[tuple(path.T)],truth['height_m'])
    assert cls[route[-1]]==0 and not lake[route[-1]] and z[route[-1]]==0
    dist=float(planet.gc_km(*geo.latlon(*path[:-1].T),*geo.latlon(*path[1:].T)).sum())
    assert abs(dist-truth['length_km'])<1e-8
    controls=read(D.parent/'fm14/marine_r1/out/MARINE_CONTROLS.json')['inputs']
    reg=next(v for v in controls if 'kunis_boundary_registration.json' in v['path'])
    assert tiles.sha256(ROOT/reg['path'])==reg['sha256']
    spec=read(ROOT/reg['path'])
    mask_path=ROOT/spec['candidate_fill']['mask_path']
    assert tiles.sha256(mask_path)==inventoried(SH,'locator_r1/out/CONTACTS.json')['seas']['Kunis']['mask_sha256']
    with Image.open(mask_path) as im:
        mask=np.asarray(im.convert('L'))!=0
    reg=spec['registration']
    def registered(lat,lon):
        w,h=reg['world_size_px']
        x,y=int(lon*w/360),int((planet.WORLD_LAT_MAX-lat)*h/(2*planet.WORLD_LAT_MAX))
        return [x,y],bool(mask[y-reg['translation_world_y'],x-reg['translation_world_x']])
    world,inside=registered(*geo.latlon(*route[-1]))
    assert inside and world==truth['terminal_world_xy']
    return geo,cls,lake,z,path,registered,dict(length_km=dist,path_yx=path.tolist(),height_m=truth['height_m'],
                terminal_kunis_world_xy=world,terminal_inside_registered_kunis=inside)


def check_section(f, meta, target):
    wet=f['native_class']==0
    stages=f['marine_stage_m']
    assert np.array_equal(np.isfinite(stages),wet) and (stages[wet].view('uint64')==0).all()
    r,c=meta['port_rc']
    assert not wet[r-1,c] and wet[r,c]
    valid=np.isfinite(f['support_m'])
    assert np.array_equal(np.argwhere(valid),[[r,c],[r+1,c],[r+2,c]])
    assert wet[valid].all() and np.array_equal(np.isfinite(f['bed_in_m']),valid)
    assert np.array_equal(np.isfinite(f['bed_out_m']),valid)
    lengths=f['support_m'][valid]
    ds=np.r_[0.,np.cumsum(lengths)]
    ins,outs=f['bed_in_m'][valid],f['bed_out_m'][valid]
    assert np.array_equal(ins[1:],outs[:-1]) and ins[0]==0 and np.all(outs<ins)
    assert np.isclose(ds[-1],116,rtol=0,atol=1e-12)
    assert np.allclose(lengths[:2],meta['pitch_m'],rtol=0,atol=1e-12) and 0<lengths[-1]<meta['pitch_m']
    faces=np.r_[ins[0],outs]
    falls=np.interp([50,100],ds,-faces)
    all_d=np.arange(1,117)
    residual=np.interp(all_d,ds,-faces)-np.array([target[0]-target[s] for s in all_d])
    return dict(axis_face_stations_m=ds.tolist(),saved_bed_m=faces.tolist(),wet_stage_cells=int(wet.sum()),
                support_cells=3,partial_cell_support_m=float(lengths[-1]),
                fall_m=falls.tolist(),reference_fall_m=[target[0]-target[s] for s in (50,100)],
                excess_fall_m=[float(residual[s-1]) for s in (50,100)],
                rms_all_offshore_m=float(np.sqrt(np.mean(residual**2))),
                max_abs_residual_m=float(abs(residual).max()),max_abs_at_m=int(np.argmax(abs(residual))+1))


def run(out):
    source=BH/'measure_r2/out/PROFILE.json'
    profile=inventoried(BH,'measure_r2/out/PROFILE.json')
    target={k['m']:k['z_m'] for k in profile}
    # Retained native raster values at the three comparator positions, independent of the fit.
    # bh21's separate raw lidar readback already verified these 1 m cells and support.
    proof=inventoried(BH,'verify_r2/out/VERIFY.json')
    assert proof['verified'] and all(target[s] is not None for s in range(117)) and target[117] is None
    geo,cls,lake,z,path,registered,route=route_controls()
    joined=D/'join_r1/out'
    rows={}
    windows={}
    records=read(joined/'JOINS.json')['records']
    originals={r['tile_id']:r for r in inventoried(SH,'fixture_r1/out/TILES.json')}
    for rec in records:
        p=joined/rec['file']
        with np.load(p) as packed:
            fields={k:packed[k] for k in packed.files if k!='_meta'}
            meta=json.loads(str(packed['_meta']))
        assert tiles.verify_committed(joined,rec,sorted(fields))==(True,'ok')
        name=rec['tile_id']
        row=check_section(fields,meta,target)
        rows[name]=row
        if name in originals:
            old=originals[name]
            original=SH/'fixture_r1/out'/old['file']
            assert tiles.sha256(original)==old['file_sha256']
            base,info=tiles.read_tile(original)
            for k,a in base.items():
                assert fields[k].dtype==a.dtype and fields[k].tobytes()==a.tobytes(),k
            # An open and a closed control still distinguish a sea passage on the saved masks.
            wet=fields['native_class']==0
            for stencil in (ndimage.generate_binary_structure(2,1),np.ones((3,3),bool)):
                labels,ncomp=ndimage.label(wet,stencil)
                assert (labels[0,0]==labels[-1,-1])== (not info['strait_blocked'])
                assert ncomp==(2 if info['strait_blocked'] else 1)
            row.update(all_original_fields_byte_exact=True,passage_open=not info['strait_blocked'])
            continue
        # Rebuild the source indices through the distinct installed inverse registration.
        n=fields['native_class'].shape[0]
        dy,dx=np.indices((n,n)).astype(float)
        dy=(dy+.5-n//2)*meta['pitch_m']
        dx=(dx-n//2)*meta['pitch_m']
        lat0,lon0=geo.latlon(*np.mean(path[-2:],axis=0))
        lat,lon=geo.latlon(*path[-2:].T)
        drift=np.array([-(lat[1]-lat[0])*planet.KM_PER_DEG,
                        planet.wrap_dlon(lon[1]-lon[0])*planet.ew_km_per_deg(lat0)])
        south,east=drift/np.linalg.norm(drift)
        def position(along, across):
            return (lat0-(south*along-east*across)/(planet.KM_PER_DEG*1000),
                    lon0+(east*along+south*across)/(planet.ew_km_per_deg(lat0)*1000))
        yy,xx=geo.inverse(*position(dy,dx))
        iy,ix=np.floor(yy+.5).astype(int),np.floor(xx+.5).astype(int)
        assert np.array_equal(iy,fields['source_y']) and np.array_equal(ix,fields['source_x'])
        for field,arr in [('native_class',cls),('lake_id',lake),('parent_height_m',z)]:
            assert np.array_equal(fields[field],arr[iy,ix],equal_nan=True)
        assert np.array_equal(fields['route_yx'],path) and np.array_equal(fields['route_height_m'],z[tuple(path.T)])
        r,c=meta['port_rc']
        assert np.array_equal([iy[r-1,c],ix[r-1,c]],path[-2])
        assert np.array_equal([iy[r,c],ix[r,c]],path[-1])
        wet=fields['native_class']==0
        assert not lake[iy[wet],ix[wet]].any() and np.all(z[iy[wet],ix[wet]]==0)
        # Check the receiving component reaches the unmodified Kunis source-centre cell.
        labels,_=ndimage.label(wet,ndimage.generate_binary_structure(2,1))
        receiving=(iy==path[-1,0])&(ix==path[-1,1])
        assert np.all(labels[receiving]==labels[r,c]) and labels[r,c]!=0
        water=[]
        for s in (50,100):
            a,b=position(s,0)
            wy,wx=geo.inverse(np.array([a]),np.array([b]))
            idx=np.floor(np.array([wy.item(),wx.item()])+.5).astype(int)
            assert np.array_equal(idx,path[-1]) and cls[tuple(idx)]==0
            world,inside=registered(a,b)
            water.append(dict(station_m=s,source_yx=idx.tolist(),world_xy=world,inside_registration=inside))
        row.update(native_cells_rechecked=n*n,wet_mask_exact=True,shore_registration=water,
                   parent_donor_m=float(fields['parent_height_m'][r-1,c]),parent_receiver_m=float(fields['parent_height_m'][r,c]))
        windows[n]=fields
    assert len(records)==len(rows)==6 and set(windows)=={120,240}
    for key in ('native_class','lake_id','source_y','source_x','parent_height_m','marine_stage_m','support_m','bed_in_m','bed_out_m'):
        assert windows[120][key].tobytes()==windows[240][key][60:180,60:180].tobytes(),key
    save(out/'VERIFY.json',dict(verified=True,route=route,sizes_km=[6,12],overlap_byte_exact=True,
         survey_profile_sha256=tiles.sha256(source),results=rows))


if __name__=='__main__':
    run(output())
