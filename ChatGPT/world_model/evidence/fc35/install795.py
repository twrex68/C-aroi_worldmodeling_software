"""Install a visually and hydraulically qualified 795 tile and its raw ground-route replacement."""
import tempfile
import xml.etree.ElementTree as ET
from rasterio.windows import Window
from fjord_site import *
from batches import verified_installation
from shelf_layers import auxiliaries,aligned_extent,place
from world_model.lp_production_store import publish


def mosaic(path,regional,tile,tf,support):
    polar=STORE/regional['vrt']
    with rasterio.open(polar) as base,rasterio.open(tile) as cut:
        chart_aff,width,height=aligned_extent(base,support['shelves'])
        xml=ET.Element('VRTDataset',rasterXSize=str(width),rasterYSize=str(height))
        ET.SubElement(xml,'SRS').text=base.crs.to_wkt()
        ET.SubElement(xml,'GeoTransform').text=','.join(str(x) for x in chart_aff.to_gdal())
        for i,name in enumerate(base.descriptions,1):
            band=ET.SubElement(xml,'VRTRasterBand',dataType='Float32',band=str(i))
            ET.SubElement(band,'Description').text=name;ET.SubElement(band,'UnitType').text='m';ET.SubElement(band,'NoDataValue').text=str(NO)
            for z in support['shelves']:
                with rasterio.open(STORE/z) as chart:place(band,STORE/z,chart,i,chart_aff,('NODATA',str(NO)))
            place(band,STORE/support['proxy'],base,i,chart_aff,('UseMaskBand','true'))
            place(band,tile,cut,i,chart_aff,None)
        path.write_bytes(ET.tostring(xml,encoding='utf-8',xml_declaration=True))
        shore={};shelf={}
        with rasterio.open(path) as merged,rasterio.open(load_json(APPROVED)['terrain']) as accepted:
            np.testing.assert_array_equal(merged.read(window=check.northern_reader.positions(merged,cut)),cut.read())
            ref_cells=accepted.height*accepted.width;control=check.northern_reader.positions(merged,accepted)
            np.testing.assert_array_equal(merged.read(window=control),accepted.read())
            wet=check.signed_valley('lp-fjord-revised-795-dry-valley-v1','revised-795-dry-valley-50m.npz')
            pts=wet['inlet_grid_rc'];xy=np.column_stack([(pts[:,1]+.5)*50.,-(pts[:,0]+.5)*50.])
            inlet=np.array(list(merged.sample(xy)))
            np.testing.assert_array_equal(inlet[:,0],wet['inlet_bed_m']);np.testing.assert_array_equal(inlet[:,1],wet['inlet_stage_m'])
            for mouth in [1,2]:
                meta=load_json(STORE/f'restart/fjords/r13-{mouth}/revised-grid.json')
                yy,xx,_=project(*tf.latlon(*meta['face_native_yx']))
                r,c=base.index(xx*50.,-yy*50.);w=Window(c-60,r-60,121,121)
                earlier=base.read(window=w);r2,c2=merged.index(xx*50.,-yy*50.);q=merged.read(window=Window(c2-60,r2-60,121,121))
                np.testing.assert_array_equal(earlier,q);has=(q[0]!=NO)&(q[1]==0.)
                shore[str(mouth)]=dict(stage_zero=int(has.sum()),retained_samples=int((q[0]!=NO).sum()),authorized_sill_m=meta['face_bed_m'],
                    measured_center=q[:,60,60].tolist(),bed_range_m=[float(q[0,has].min()),float(q[0,has].max())] if has.any() else [])
                assert has.any()
            from regional_support import CHARTS
            from rasterio.warp import transform
            for (region,route),warp in zip(CHARTS,support['shelves']):
                tested=0;supplied=0;previously_known=0
                with rasterio.open(STORE/route) as chart,rasterio.open(STORE/warp) as own:
                    small=chart.read(1,out_shape=(64,64));valid=np.argwhere(small!=chart.nodata)
                    if not len(valid):raise ValueError(('Missing shelf source',route))
                    for j in np.unique(np.linspace(0,len(valid)-1,min(19,len(valid)),dtype=int)):
                        pt=valid[j];px,py=chart.xy(int((pt[0]+.5)*chart.height/64),int((pt[1]+.5)*chart.width/64))
                        xx,yy=transform(chart.crs,base.crs,[px],[py])
                        def read(ds):
                            ry,cx=ds.index(xx[0],yy[0]);return ds.read([1,2],window=Window(cx-12,ry-12,25,25),boundless=True,fill_value=NO)
                        old=read(base);actual=read(merged);original=read(own)
                        retained=old[0]!=NO;extra=(original[0]!=NO)&~retained
                        np.testing.assert_array_equal(actual[:,retained],old[:,retained])
                        np.testing.assert_array_equal(actual[:,extra],original[:,extra])
                        assert np.all(actual[1,extra]==0.)
                        tested+=original.shape[1]*original.shape[2];supplied+=int(extra.sum());previously_known+=int(retained.sum())
                assert supplied>0,('No physical shelf gaps were filled',route)
                shelf[str(region)]=dict(source=route,warped_source=warp,checked_samples=tested,regional_samples_exact=previously_known,supplied_bed_and_stage_samples=supplied)
        return dict(base_vrt=regional['vrt'],base_sha256=file_identity(polar)['sha256'],base_queue=regional['queue'],base_ordinary_squares=regional['plots'],shelf_support=support,
            replacement_shape=[cut.height,cut.width],replacement_bounds=list(cut.bounds),approved_native_reference_cells=ref_cells,
            checked_inlet_samples=472,both_revised_mouths=shore,regional_outer_shelf=shelf)

def main(a):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    approval=load_json(HERE/'VALLEY_VISUAL.json');proof=HERE/approval['report'];evidence=load_json(proof)
    assert file_identity(proof)==approval['report_identity'] and evidence['registry']==declared.record()['registry_sha256']
    read=evidence['current_total_795_routes']
    assert read['signed_dry_origins']==read['signed_dry_reaching_inlet']==129897
    assert read['new_ground_without_an_outlet']==read['signed_795_diverted_to_upland']==0
    assert evidence['wet_head_exact_native_samples']==472
    source=load_json(HERE/evidence['built']);manifest=load_json(STORE/source['release'])
    tif=STORE/source['terrain'];mask=STORE/source['ownership'];record=STORE/source['candidate_restart']
    for path in (tif,mask,record):assert file_identity(path)==manifest['files'][path.relative_to(STORE).as_posix()]
    native=proof.parent/'795-native.png';flow=proof.parent/'ROUTES.npz'
    assert file_identity(native)==evidence['native_relief']['rendered'] and source['identity']==approval['raster_identity']==file_identity(tif)
    assert file_identity(flow)==evidence['drainage_identity']
    # An independent read of the retained full catchment and its absorbing
    # boundaries allows later builders to connect without copying a decorative mask.
    with np.load(flow) as graph:
        old=graph['enrolled_795_dry'];end=graph['terminal_index'];wet=graph['marine_inlet'];outside=graph['ordinary_external_receiver']
        assert old.sum()==129897 and wet.sum()==472 and np.all(wet[end[old]])
        assert np.all((wet|outside)[end]) and np.all(graph['height_m'][wet]==0.)
    loc=source['terrain'][len('terrain/'):].removesuffix('/terrain.tif')
    review='restart/'+loc+'/verified.json';access='drainage/'+loc+'/receiver-graph.npz'
    figure='restart/'+loc+'/native-relief.png';index='restart/'+loc+'/installation.json'
    regional,queue=verified_installation(STORE,declared.record()['registry_sha256'])
    assert regional and any(r['terrain'].startswith('terrain/fjords/v5/specialist-763-bd6896af4f87') for r in queue['completed'])
    reg_id=Path(regional['vrt']).parent.name.removeprefix('northern-')
    mosaic_file='terrain/'+loc+'/regional-'+reg_id+'-and-shelves/LP-northern-fjords-with-795-50m.vrt'
    index='restart/'+loc+'/regional-'+reg_id+'-and-shelves/installation.json'
    tf=NativeTransform.from_json(root/FRAME)
    with tempfile.TemporaryDirectory(dir=a.work) as temp:
        work=Path(temp);doc=work/'verified.json'
        shelf_support=auxiliaries(regional,work,evidence['registry'])
        vrt=work/'northern.vrt';gis=mosaic(vrt,regional,tif,tf,shelf_support)
        destination=dict(polar_vrt=mosaic_file,underlying_regional=regional['vrt'],geographic_readback=gis,scope='Replacement for the generated LP-F4 795 dry floor, sidewall and adjoining northern ground within the recorded native bounds.',
            terrain=source['terrain'],registry=evidence['registry'],tile=source['tile'],source_identity=source['identity'],ownership=source['ownership'],
            governing_controls='D-121 dry valley and revised bank; 472 exact inlet bed/stage controls; preserved R13 geography and approved F3 heights.',
            terrain_bands=['Terrain or bed elevation (m)','Water surface (m)'],drainage=access,native_relief=figure,independent_readback=review,
            priority='Both 50 m bands cover the corrected 795 working rectangle and its northern continuation. The rest of the VRT reads from the independently checked regional chart.',
            source_candidate=source['release'],source_restart=source['candidate_restart'],raw_receiver_semantics='receiver_index identifies a lower adjacent physical point, or -1 at the authoritative inlet and verified outward upland boundary.',
            dry_origins_to_ruled_inlet=read['signed_dry_reaching_inlet'],new_upland_downstream_handoffs=read['new_ground_leaving_to_proven_upland'])
        save(doc,dict(**evidence,visual_selection=approval['inspection']))
        journal=work/'installation.json';save(journal,destination)
        payload={p.relative_to(STORE).as_posix():(p,file_identity(p)) for p in (tif,mask,record)}
        payload.update({key:(local,file_identity(local)) for key,local in [(review,doc),(index,journal),(access,flow),(figure,native),(mosaic_file,vrt)]})
        receipt=publish(STORE,'qualified-795-local-valley-'+source['identity']['sha256'][:14]+'-'+file_identity(journal)['sha256'][:9],payload,
            dict(registry=evidence['registry'],scope='Verified v6 795 local terrain replacement and 76-stroke catchment drainage',installation=index),load_json(POLICY),work)
        installed=load_json(STORE/receipt['manifest'])
        for key,(_,identity) in payload.items():assert file_identity(STORE/key)==installed['files'][key]==identity
        with rasterio.open(STORE/mosaic_file) as delivered,rasterio.open(tif) as cut:
            np.testing.assert_array_equal(delivered.read(window=check.northern_reader.positions(delivered,cut)),cut.read())
    save(a.out/'PUBLISHED.json',dict(**destination,release=receipt['manifest'],installation=index))
if __name__=='__main__':dispatch(main)
