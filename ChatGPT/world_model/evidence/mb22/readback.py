"""Read the saved half-grids, recompute face exchange and follow both routes through their common sill."""
import numpy as np
from scipy import ndimage
from handoff import D,E,ROOT,PassageChart,inventoried,output,read,save,tiles,metric
import sys
sys.path.insert(0,str(E/'mp22'))
from native_edges import spans


def coast_controls():
    native = inventoried(E/'fq21','native_r2/out/BINDING.json')['sources']
    parent = ROOT/native['parent']['path']
    assert tiles.sha256(parent)==native['parent']['sha256']
    heights = np.load(parent,mmap_mode='r')
    routes = inventoried(E/'sh21','check_r3/out/ROUTES.json')['results']
    details = {}
    for sea,record in routes.items():
        w=record['witness']
        z=heights[tuple(np.array(w['native_path_yx']).T)]
        np.testing.assert_array_equal(z,w['height_m'])
        assert z[-1]==0 and np.all(np.diff(z)<0)
        details[sea]=dict(steps=len(z)-1,stage_m=float(z[-1]))
    joins=inventoried(E/'ax22','build_r1/out/JOINS.json')
    for rec in joins['records']:
        p=E/'ax22/build_r1/out'/rec['file']
        assert tiles.sha256(p)==rec['file_sha256']
        f,m=tiles.read_tile(p)
        wet=f['native_class']==0
        assert np.all(f['marine_stage_m'][wet]==0) and m['stage_m']==0
        assert np.count_nonzero((f['shelf_native_index']>=0)&~f['shelf_bed_valid'])==199
        np.testing.assert_array_equal(f['route_yx'],routes['Kunis']['witness']['native_path_yx'])
    return details


def route_edges(world,chart):
    # Between affine boundary events the archive pixel and every sheet class
    # are constant. Include the exact boundary coordinates as well.
    lon=(world[:,0]+.5)*360/8192
    lat=metric.WORLD_LAT_MAX*(1-2*(world[:,1]+.5)/3848)
    frames=[(np.array(g.inverse(lat,lon)).T,cls) for g,cls in chart.sheets]
    archived=(world-[1050,1850])[:,::-1]
    minimum=np.inf
    bad=0
    for j in range(len(world)-1):
        breaks={0.,1.}
        for coords,shape in [(archived,chart.bed.shape)]+[(yx,z.shape) for yx,z in frames]:
            breaks.update(spans(coords[j],coords[j+1]-coords[j],shape))
        bounds=sorted(breaks)
        breaks.update((a+b)/2 for a,b in zip(bounds,bounds[1:]))
        t=np.array(sorted(breaks))[:,None]
        def cells(coords):
            return np.floor(coords[j]+t*(coords[j+1]-coords[j])+.5).astype(int).T
        ay,ax=cells(archived)
        depths=-chart.bed[ay,ax]
        minimum=min(minimum,float(depths.min()))
        invalid=~chart.wet[ay,ax] | (depths<20)
        cover=np.zeros(len(t),np.uint8)
        for i,(coords,z) in enumerate(frames):
            y,x=cells(coords)
            hit=(y>=0)&(x>=0)&(y<z.shape[0])&(x<z.shape[1])
            cover[hit]|=1<<i
            invalid[hit]|=z[y[hit],x[hit]]!=0
        bad+=int(invalid.any() or not cover.all() or not (cover[1:] & cover[:-1]).all())
    return dict(min_archive_depth_m=minimum,blocked_source_edges=bad)


def run(out):
    base=D/'build_r1/out'
    built=D/'build_r2/out'
    chart=PassageChart()
    cases={}
    for extent,rec in read(built/'JOINS.json')['fixtures'].items():
        radius=int(extent)*500
        name=rec['file']
        assert tiles.sha256(built/name)==rec['sha256']
        result={}
        with np.load(built/name) as f, np.load(base/name) as old:
            for half,sea,pitch in [('shelf','Libera',250),('basin','Kunis',1000)]:
                z=f[half+'_bed_m']
                original=old[half+'_bed_m']
                wet=f[half+'_wet']
                np.testing.assert_array_equal(wet,np.isfinite(z))
                np.testing.assert_array_equal(wet,old[half+'_wet'])
                np.testing.assert_array_equal(f[half+'_coverage'],old[half+'_coverage'])
                assert np.all(z[wet]>=original[wet]) and np.all(z[wet]<0)
                # Every point in the archived near-awash hazard band is fixed.
                hazards=wet & (original>=-2)
                np.testing.assert_array_equal(original[hazards],z[hazards])
                route=f[half+'_route_rc']
                assert len(route)>1 and np.all(np.abs(np.diff(route,axis=0)).sum(axis=1)==1)
                start=rec['ports'][sea]['grid_rc']
                assert route[0].tolist()==start
                goal=(len(z)//2,z.shape[1]-1 if half=='shelf' else 0)
                assert tuple(route[-1])==goal and z[goal]==-500
                passable=z<=-20
                groups,_=ndimage.label(passable)
                assert groups[tuple(start)]==groups[goal]!=0
                xx=route[:,1]*pitch-(radius if half=='shelf' else 0)
                yy=route[:,0]*pitch-radius
                world=np.column_stack([xx,yy]) @ chart.axes/chart.scale+chart.center
                entry=np.array(rec['ports'][sea]['source_xy'])
                snap=float(np.linalg.norm((world[0]-entry)*chart.scale))
                assert snap<=pitch/np.sqrt(2)+1e-8
                # Include the snap from the exact archived approach, not just the nodes.
                edges=route_edges(np.vstack((entry,world)),chart)
                clear=float(-z[tuple(route.T)].max())
                assert clear>=20
                result[sea]=dict(**edges,steps=len(route)-1,clearance_m=clear,snap_m=snap,
                    affected_nodes=int(np.count_nonzero(z[wet]!=original[wet])),
                    preserved_hazard_nodes=int(hazards.sum()))
            shelf,basin=f['shelf_bed_m'],f['basin_bed_m']
            np.testing.assert_array_equal(shelf[::4,-1],basin[:,0])
            np.testing.assert_array_equal(f['shelf_wet'][::4,-1],f['basin_wet'][:,0])
            face=f['face_bed_m']
            raw_depth=-face
            ok=raw_depth>=20
            labels,_=ndimage.label(ok)
            through=(labels==labels[len(labels)//2]) & ok
            np.testing.assert_array_equal(through,f['face_open'])
            raw_area=float(np.sum(raw_depth[through],dtype=float)*250)
            operator=f['shelf_face_area_m2']
            grouped=f['basin_face_area_m2']
            np.testing.assert_allclose(operator,np.where(through,raw_depth.astype(float)*250*(30e6/raw_area),0),rtol=1e-14)
            np.testing.assert_allclose(grouped,operator.reshape(-1,4).sum(axis=1),rtol=0,atol=0)
            np.testing.assert_allclose(grouped.sum(),30e6,rtol=0,atol=2e-8)
            # Piecewise-constant normal velocity on each basin face. Exchange
            # leaving the shelf must enter the basin for non-uniform flow too.
            speed=np.linspace(-.8,1.2,len(grouped))
            imbalance=float(operator@np.repeat(speed,4)-grouped@speed)
            assert abs(imbalance)<1e-7
            assert not np.any(np.minimum(raw_depth,19)>=20)
            shared_sill=int(len(through)//2)
            assert through[shared_sill] and operator[shared_sill]>0
            result.update(raw_area_m2=raw_area,solver_area_m2=float(grouped.sum()),
                threshold_midpoint_width_km=float(through.sum()*.25),
                exact_threshold_face_midpoints=int((raw_depth==20).sum()),
                shared_nodes=len(basin),face_height_mismatch_m=0.,
                flux_imbalance_m3_s=imbalance,wet_mask_matches=True)
        cases[extent]=result
    save(out/'VERIFY.json',dict(fixtures=cases,island_controls=coast_controls(),
        saved_grid_checks=True,source_edges_pass=all(row[sea]['blocked_source_edges']==0
            for row in cases.values() for sea in ('Libera','Kunis'))))


if __name__=='__main__':
    run(output())
