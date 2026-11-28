"""Read every saved fork tile and install a paired-stage VRT over the earlier northern terrain."""
import hashlib
import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from rasterio.vrt import WarpedVRT
from regional_support import CHARTS
from batches import committed_indices,verified_installation
from faces import DIRECTIONS,towards_face
from scipy import ndimage as nd

from sites import APPROVED, HERE, FRAME, MASTER, POLICY, STORE, SIZE, dispatch, save, signed_profiles
from cearoi_native_geom_v1 import NativeTransform
from chart import project
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.obligations.epoch import permits_fjord_checkpoint,require_fjord_epoch,fjord_catalogue_key,supports_local_wave
from world_model.safe_io import file_identity, load_json

NO=-9999.

def positions(dst,src):
    window=from_bounds(*src.bounds,dst.transform).round_offsets().round_lengths()
    assert int(window.height)==src.height and int(window.width)==src.width
    return window

def source(band,filename,i,rows,cols,y,x):
    entry=ET.SubElement(band,'SimpleSource')
    ET.SubElement(entry,'SourceFilename',relativeToVRT='0').text=str(filename.resolve())
    ET.SubElement(entry,'SourceBand').text=str(i)
    ET.SubElement(entry,'SrcRect',xOff='0',yOff='0',xSize=str(cols),ySize=str(rows))
    ET.SubElement(entry,'DstRect',xOff=str(int(x)),yOff=str(int(y)),xSize=str(cols),ySize=str(rows))

def routes(rec, tile, data, prior, profiles, transform):
    off=profiles['feature_offsets'];records=[]
    for name in (rec['parent'],rec['branch']):
        index=int(np.flatnonzero(profiles['feature_id']==name).item())
        lo,hi=off[index:index+2]
        ry,cx,_=project(*transform.latlon(*profiles['native_yx'][lo:hi].T))
        bed=profiles['floor_m'][lo:hi]; length=profiles['chainage_m'][lo:hi]
        stations=np.unique(np.r_[length,np.arange(0.,length[-1],25.)])
        y=-50.*np.interp(stations,length,ry);x=50.*np.interp(stations,length,cx)
        r=np.floor((tile.transform.f-y)/50.).astype(int)
        c=np.floor((x-tile.transform.c)/50.).astype(int)
        underwater=np.interp(stations,length,bed)<-1.
        inside=(r>=1)&(c>=1)&(r<SIZE-1)&(c<SIZE-1)&underwater
        r,c=r[inside],c[inside]
        if not len(r):
            records.append(dict(name=name,chart_stations=0));continue
        previously_wet=prior[1,r,c]==0.
        connected=nd.maximum_filter((data[1]==0.).astype('uint8'),size=3)
        missing=previously_wet&(connected[r,c]==0)
        records.append(dict(name=name,chart_stations=len(r),formerly_wet=int(previously_wet.sum()),
            missing_wet_centres=int(missing.sum())))
        assert not missing.any(),(rec['plate'],name,int(missing.sum()))
    return records

def run(a):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    files=sorted(HERE.glob('build_r*/out/BUILT.json'))+sorted(HERE.glob('join_r*/out/BUILT.json'))+sorted(HERE.glob('regional_r*/out/BUILT.json'),key=lambda f:int(f.parents[1].name.split('_r')[-1]))
    lookup=load_json(HERE/'sites_r2/out/SITES.json')
    from sites import verify_production_inputs
    verify_production_inputs(lookup)
    reg=declared.record()['registry_sha256']
    require_fjord_epoch(reg)
    active={};deferred=[];history=[]
    preceding,old_queue=verified_installation(STORE,reg)
    prior_records={};prior_observations={}
    if preceding:
        prior_records={tuple(v['tile']):v for v in old_queue['completed']}
        prior_observations={tuple(v['tile']):v for v in preceding['sites']}
    for f in files:
        owner=f.parents[2]/(f.parents[1].name+'_owner.result.json')
        if not owner.is_file() or load_json(owner)['exit_code']!=0:continue
        record=load_json(f)
        if not supports_local_wave(record,reg):continue
        deferred+=record['deferred']
        history.extend(rec for rec in record['products'] if rec.get('version',0)>=3)
    # A fresh production round can resume completely from the installed catalogue
    # and manifest-last receipts after its local intermediate reports are archived.
    if preceding:deferred+=old_queue['deferred']
    history+=list(prior_records.values())
    for group in committed_indices(STORE,reg):
        history+=group['products'];deferred+=group.get('deferred',[])
    from lineage import active_products
    active=active_products(history)
    unresolved={tuple(r['tile']):r for r in deferred if tuple(r['tile']) not in active}
    deferred=[unresolved[k] for k in sorted(unresolved)]
    rows=[active[k] for k in sorted(active)]
    assert rows and len({tuple(r['tile']) for r in rows})==len(rows)
    assert all(permits_fjord_checkpoint(r['registry'],reg) for r in rows)
    assert all(r.get("d110_reviewed") for r in rows), "Fine district boundary repair is pending"
    controls=load_json(APPROVED);ref=Path(controls['terrain'])
    profiles=signed_profiles();transform=NativeTransform.from_json(root/FRAME)
    from build import NATIVE
    from fine import District,DIGEST
    with np.load(root/NATIVE) as native:district=District(root,transform,native['cls'],native['lake_id'])
    tiles=[STORE/r['terrain'] for r in rows]
    observations=[];recent_tiles=[]
    with rasterio.open(STORE/MASTER) as master, rasterio.open(ref) as approved:
        # SimpleSource for both bands means a dry cell in the upper tile
        # correctly replaces older water. Each tile contains both inherited bands.
        vrt=ET.Element('VRTDataset',rasterXSize=str(master.width),rasterYSize=str(master.height))
        ET.SubElement(vrt,'SRS').text=master.crs.to_wkt()
        ET.SubElement(vrt,'GeoTransform').text=','.join(str(x) for x in master.transform.to_gdal())
        bands=[]
        for i,name in enumerate(master.descriptions,1):
            b=ET.SubElement(vrt,'VRTRasterBand',dataType='Float32',band=str(i));bands.append(b)
            ET.SubElement(b,'Description').text=name;ET.SubElement(b,'UnitType').text='m'
            ET.SubElement(b,'NoDataValue').text=str(NO)
            source(b,STORE/MASTER,i,master.height,master.width,0,0)
        for rec,path in zip(rows,tiles):
            rc=tuple(rec['tile']);previous_record=prior_records.get(rc,{})
            same=previous_record.get('identity')==rec['identity']
            if same and 'west' in rec:
                west=(rc[0],rc[1]-1)
                same=prior_records.get(west,{}).get('identity')==active[west]['identity']
            for side,dy,dx in DIRECTIONS:
                if same and side in rec.get('seam_controls',{}):
                    other=(rc[0]+dy,rc[1]+dx)
                    same=prior_records.get(other,{}).get('identity')==active[other]['identity']
            if same and prior_observations.get(rc,{}).get('d110_source')==DIGEST:
                observations.append(prior_observations[rc])
                row=rc[0]*SIZE+round(master.transform.f/50.)
                col=rc[1]*SIZE-round(master.transform.c/50.)
                for i,b in enumerate(bands,1):
                    source(b,path,i,SIZE,SIZE,row,col)
                continue
            recent_tiles.append(path)
            manifest=load_json(STORE/rec['release'])
            assert manifest['files'][rec['terrain']]==rec['identity']==file_identity(path)
            with rasterio.open(path) as t:
                box=positions(master,t);base=master.read(window=box)
                data=t.read();assert data.shape==(2,SIZE,SIZE)
                # Where the reference fork overlaps this tile it owns both bands.
                window=from_bounds(*t.bounds,approved.transform).round_offsets().round_lengths()
                prior=approved.read(window=window,boundless=True,fill_value=NO)
                shelf_cells=np.zeros((SIZE,SIZE),bool)
                if rec.get('version',0)>=4:
                    for _,name in CHARTS:
                        with rasterio.open(STORE/name) as src, WarpedVRT(src,crs=t.crs,transform=t.transform,
                            width=SIZE,height=SIZE,src_nodata=src.nodata,nodata=NO) as display:
                            ref_shelf=display.read([1,2]);has=ref_shelf[0]!=NO
                            base[:,has]=ref_shelf[:,has];shelf_cells|=has
                    assert int(shelf_cells.sum())==rec['retained_shelf_display_cells']
                fixed_ref=prior[0]!=NO
                native_land,detail=district.window(t.transform,(SIZE,SIZE))
                outside=native_land & ~detail & ~fixed_ref
                np.testing.assert_array_equal(data[:,outside],base[:,outside])
                missing_local=native_land & detail & (data[0]==NO)
                if missing_local.any():raise ValueError(('Unbuilt ground inside detailed district',rc,int(missing_local.sum())))
                np.testing.assert_array_equal(data[:,fixed_ref],prior[:,fixed_ref])
                old=base[0]!=NO
                masks=STORE/rec['ownership']
                assert file_identity(masks)==manifest['files'][rec['ownership']]
                with np.load(masks) as ownership:
                    released=ownership['ordinary_released'];pins=ownership['drawn_pins']
                    fixed=old&~fixed_ref&~released
                    if rec.get('version',0)>=4:
                        np.testing.assert_array_equal(shelf_cells,ownership['shelf'])
                        assert not np.any(released&shelf_cells)
                        assert int(ownership['new_coastal_face'].sum())==rec['new_coastal_face_cells']
                    np.testing.assert_array_equal(fixed,ownership['fixed'])
                if 'west' in rec:
                    with rasterio.open(STORE/active[(rec['tile'][0],rec['tile'][1]-1)]['terrain']) as west,np.load(masks) as own:
                        np.testing.assert_array_equal(west.read()[:,:,-1],own['west_last'])
                        clear=~(fixed|pins)[:,:8]
                        np.testing.assert_array_equal(data[:,:,:8][:,clear],own['west_ghost'][:,clear])
                for side,dy,dx in DIRECTIONS:
                    if side not in rec.get('seam_controls',{}):continue
                    neighbour=active[(rc[0]+dy,rc[1]+dx)]
                    with rasterio.open(STORE/neighbour['terrain']) as adjacent,np.load(masks) as own:
                        np.testing.assert_array_equal(towards_face(adjacent.read(),side)[:,:,-1],own['neighbour_'+side])
                        allowed=~own['face_fixed_'+side]
                        np.testing.assert_array_equal(towards_face(data,side)[:,:,:8][:,allowed],own['face_'+side][:,allowed])
                assert not np.any(released & ((base[1]!=0.)|pins))
                np.testing.assert_array_equal(data[:,fixed],base[:,fixed])
                np.testing.assert_array_equal(data[:,pins&~fixed_ref],base[:,pins&~fixed_ref])
                dry=(data[0]!=NO)&(data[1]==NO);wet=data[1]!=NO
                added_dry=dry&~old&~fixed_ref;added_wet=wet&~old&~fixed_ref
                assert int(np.sum(released&dry))==rec['former_wet_now_dry']
                assert int(np.sum(released&wet&(base[0]!=data[0])))==rec['regraded_bed']
                assert np.sum(added_dry)==rec['dry_added'] and np.sum(added_wet)==rec['wet_added']
                assert np.all(data[0,added_dry]>0) and np.all(data[0,added_wet]<data[1,added_wet])
                assert np.all(data[1,added_wet]==0.)
                labels,_=nd.label(wet)
                existing=np.unique(labels[(base[1]!=NO)|fixed_ref])
                exits=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1],existing]);exits=exits[exits!=0]
                isolated=added_wet&~np.isin(labels,exits)
                report=dict(plate=rec['plate'],branch=rec['branch'],tile=rec['tile'],old_exact=int(fixed.sum()),
                    approved_exact=int(fixed_ref.sum()),dry_added=int(added_dry.sum()),wet_added=int(added_wet.sum()),
                    ordinary_bed_changed=rec['regraded_bed'],old_wet_now_dry=rec['former_wet_now_dry'],
                    fixed_independent_shelf=int(shelf_cells.sum()),coastal_face_cells=rec.get('new_coastal_face_cells',0),
                    unbuilt_cells=int((data[0]==NO).sum()), complete_local_coverage=bool((data[0]!=NO).all()),
                    fitted_neighbour_faces=list(rec.get('seam_controls',{})),
                    joined_west=rec.get('west'),exact_overlap_columns=rec.get('exact_source_columns'),
                    signed_station_cells=int(pins.sum()),
                    unsupported_disconnected_wet=int(isolated.sum()),
                    drawn_routes=routes(rec,t,data,base,profiles,transform),
                    d110_source=DIGEST,d110_missing=int(missing_local.sum()),d110_adjacent_ground_verified=int(outside.sum()),
                    d110_district_ground=int((native_land&detail).sum()),
                    dry_height_p05_p50_p95_m=np.percentile(data[0,added_dry],[5,50,95]).tolist() if added_dry.any() else [])
                assert not isolated.any(),report
                observations.append(report)
                for i,b in enumerate(bands,1):
                    source(b,path,i,t.height,t.width,box.row_off,box.col_off)
        win=positions(master,approved)
        for i,b in enumerate(bands,1):
            source(b,ref,i,approved.height,approved.width,win.row_off,win.col_off)
        xml=ET.tostring(vrt,encoding='utf-8',xml_declaration=True)
    screen=HERE/'eligibility_r2/out/ELIGIBILITY.json'
    screened=load_json(screen) if screen.is_file() else None
    if screened:assert permits_fjord_checkpoint(screened['registry'],reg)
    qualified=file_identity(screen)['sha256'] if screened else ''
    key=fjord_catalogue_key(xml,qualified,deferred,reg)
    relative=f'terrain/fjords/v5/northern-{key}/LP-northern-fjords-50m.vrt'
    queue=f'restart/fjords/v5/northern-{key}/fork-queue.json'
    inventory=f'restart/fjords/v5/northern-{key}/installation.json'
    unique={tuple(r['tile']) for r in rows};waiting=[v for v in lookup['queue'] if tuple(v['tile']) not in unique]
    policy=load_json(POLICY)
    with tempfile.TemporaryDirectory(dir=a.work) as temp:
        scratch=Path(temp);vrt=scratch/'northern.vrt';vrt.write_bytes(xml)
        with rasterio.open(vrt) as current, rasterio.open(ref) as t:
            np.testing.assert_array_equal(current.read(window=positions(current,t)),t.read())
            for path in recent_tiles:
                with rasterio.open(path) as tile:
                    actual=current.read(window=positions(current,tile))
                    np.testing.assert_array_equal(actual,tile.read())
        q=scratch/'queue.json';save(q,dict(profile=lookup['source'],registry=reg,tiles=lookup['distinct_tiles'],
            source_forks=lookup['eligible_forks'],completed=rows,remaining=waiting,deferred=deferred))
        journal=scratch/'installation.json'
        result=dict(status='PASS',registry=reg,source_master=MASTER,reference=controls['terrain'],reference_verified=True,
            reference_identity=file_identity(ref),plots=len(rows),plates=sorted({r['plate'] for r in rows}),
            active_numeric_cells=sum(r['active_cells'] for r in rows),
            complete_rectangles=sum(r['remaining_unbuilt']==0 for r in rows),
            total_distinct_source_forks=lookup['eligible_forks'],indexed_source_squares=lookup['distinct_tiles'],
            indexed_source_squares_completed=lookup['distinct_tiles']-len(waiting),
            adjoining_nonqueue_squares=len(rows)-(lookup['distinct_tiles']-len(waiting)),
            total_new_dry=sum(r['dry_added'] for r in rows),total_new_wet=sum(r['wet_added'] for r in rows),
            ordinary_bed_changed=sum(r['regraded_bed'] for r in rows),
            previous_wet_now_dry=sum(r['former_wet_now_dry'] for r in rows),
            whole_fjord_coverage_complete=False,all_tiles_verified=True,sites=observations,vrt=relative,remaining=len(waiting),queue=queue,
            deferred_count=len(deferred))
        external_screen='restart/fjords/v5/eligibility-'+qualified[:16]+'.json' if screened else None
        if screened:
            by_status={tuple(v['tile']):v['status'] for v in screened['sites']}
            eligible=[v for v in waiting if by_status[tuple(v['tile'])]=='Passes ordinary marine construction screen'
                      and tuple(v['tile']) not in unresolved]
            result.update(ordinary_screen=external_screen,remaining_ordinary_screen=len(eligible),
                remaining_mixed_or_numerically_deferred=len(waiting)-len(eligible))
        save(journal,result)
        paths={k:(v,file_identity(v)) for k,v in ((relative,vrt),(queue,q),(inventory,journal))}
        if screened:paths[external_screen]=(screen,file_identity(screen))
        pub=publish(STORE,'northern-fjords-v5-'+key,paths,dict(scope='50 m northern banks and fork catalogue',registry=reg,
            coverage_complete=False),policy,scratch)
        for k,(_,ident) in paths.items():assert file_identity(STORE/k)==ident
    receipt=dict(**result,release=pub['manifest'],fresh_full_reads=len(recent_tiles),
        previously_verified_reads=len(rows)-len(recent_tiles))
    # Keep the growing, independently verified per-square records in the immutable F index.
    # A continuing round needs only the summary and exact index identity in local accounting.
    if Path(os.environ.get('CEAROI_FJORD_ROUND',HERE)).resolve()!=HERE.resolve():
        receipt.pop('sites');receipt['full_observations']=inventory
        receipt['full_observations_identity']=file_identity(STORE/inventory)
    save(a.out/'CHECK.json',receipt)

if __name__=='__main__':
    dispatch(run)
