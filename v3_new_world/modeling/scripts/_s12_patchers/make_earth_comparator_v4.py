"""REUSE CHECK: extend the saved comparator and its installed invocation line.

Search: code_inventory, scripts for GeoTIFF, PixelIsArea, sample-centre bounds.
Closest: anchors v3 has Point-only sampling; extend it, not a second reader.
Acquisition v3/readback already retain Area TIFFs and verify export boundaries;
reuse their raw bytes. Completion v8/runner v46 need only new-version bindings.
No shaping, bank qualification, new projection library or terrain acceptance.
Source: OGC GeoTIFF raster-space specification; GDAL RFC33 distinguishes its
area geotransform convention from the raw TIFF tiepoints used here by Pillow.
"""
from pathlib import Path
import ast
import hashlib

HERE = Path(__file__).resolve().parents[1]

GEOMETRY = r'''
def geotiff_sample_geometry(tags, shape, expected_raster_type=None):
    """Raw TIFF tags -> first sample centre, not a GDAL corner geotransform.

    OGC GeoTIFF: Area (0,0) is a corner; Point (0,0) is a posting.
    Sampling raster values at cell centres requires +0.5 only for raw Area.
    Restrict to explicitly geographic, north-up, degree WGS84 rasters; reject
    unsupported transforms instead of silently treating them as this case.
    """
    _need(34264 not in tags, 'matrix transform requires separate qualification')
    scale=tuple(tags.get(33550,())); tie=tuple(tags.get(33922,()))
    keys=tuple(tags.get(34735,()))
    _need(len(keys)>=4 and keys[0]==1 and len(keys)==4+4*keys[3], 'malformed GeoKey directory')
    ids=[keys[i] for i in range(4,len(keys),4)]
    _need(len(set(ids))==len(ids), 'duplicate GeoKeys')
    decoded={keys[i]:keys[i+3] for i in range(4,len(keys),4) if keys[i+1]==0 and keys[i+2]==1}
    raster_type=decoded.get(1025)
    _need(decoded.get(1024)==2 and decoded.get(2048)==4326
          and decoded.get(2054,9102)==9102, 'requires geographic WGS84 degree coordinates')
    _need(raster_type in (1,2), 'unknown or missing raster registration')
    _need(expected_raster_type is None or raster_type==expected_raster_type, 'raster registration conflicts with source declaration')
    _need(len(scale)==3 and len(tie)==6 and np.isfinite(scale+tie).all()
          and min(scale[:2])>0 and tie[2]==0, 'unsupported GeoTIFF transform')
    _need(len(shape)==2 and min(shape)>1 and np.prod(shape)<=20_000_000, 'invalid or oversized DEM shape')
    offset=.5 if raster_type==1 else 0.
    west=tie[3]+(offset-tie[0])*scale[0]
    north=tie[4]-(offset-tie[1])*scale[1]
    h,w=shape;east=west+(w-1)*scale[0];south=north-(h-1)*scale[1]
    _need(-180<=west<east<=180 and -90<=south<north<=90, 'unsupported wrap or invalid geographic bounds')
    return {'scale':scale,'first_sample_lon_lat':[west,north],
            'raster_type':raster_type,'registration':'PixelIsArea' if raster_type==1 else 'PixelIsPoint',
            'raw_raster_sample_offset':offset,
            'sample_centre_bounds_wgs84':[west,south,east,north],
            'cell_footprint_bounds_wgs84':[west-scale[0]/2,south-scale[1]/2,east+scale[0]/2,north+scale[1]/2]}


'''

CHECKS = r'''
    # Registration tests extend the saved-CLI qualification; fixtures never
    # enter a scientific bank. Both files represent the SAME physical plane.
    import io, zipfile
    from PIL import Image, TiffImagePlugin
    import c1_dem_anchors_v3 as PARENT
    yy,xx=np.mgrid[:512,:512];plane=(7*xx+3*yy).astype(np.float32)
    fixtures=out/'registration_fixtures.zip';members=[]
    with zipfile.ZipFile(fixtures,'x',compression=zipfile.ZIP_STORED) as bundle:
        for registration in (1,2):
            tags=TiffImagePlugin.ImageFileDirectory_v2()
            tags[33550]=(.001,.001,0.)
            tags[33922]=(0.,0.,0.,9.744+(0 if registration==1 else .0005),40.256-(0 if registration==1 else .0005),0.)
            tags[34735]=(1,1,0,4,1024,0,1,2,1025,0,1,registration,2048,0,1,4326,2054,0,1,9102)
            stream=io.BytesIO();Image.fromarray(plane).save(stream,format='TIFF',tiffinfo=tags)
            raw=stream.getvalue();member=str(registration)+'.tif';bundle.writestr(member,raw)
            members.append({'id':member,'format':'geographic_geotiff_zip','raster_type':registration,
                            'path':str(fixtures.resolve()),'member':member,'member_sha256':hashlib.sha256(raw).hexdigest(),
                            'centre_wgs84':[40.,10.]})
    for row in members:row['sha256']=PV.sha256(fixtures)
    area,ag=ANCHOR.source_grid(members[0],10.,.25,{})
    point,pg=ANCHOR.source_grid(members[1],10.,.25,{})
    north,east=ANCHOR._grid(10.,.25)
    lat=40+north/ANCHOR.KM_PER_DEG_EARTH;lon=10+east/(ANCHOR.KM_PER_DEG_EARTH*np.cos(np.radians(40)))
    expected=7*((lon-9.744)/.001-.5)+3*((40.256-lat)/.001-.5)
    assert np.allclose(area,expected,rtol=0,atol=1e-8) and np.allclose(point,expected,rtol=0,atol=1e-8)
    assert np.allclose(area,point,rtol=0,atol=1e-8)
    checks.append({'case':'raw Area and Point TIFFs recover identical analytic physical plane; correct half-cell registration','passed':True})
    expect_hold(lambda:ANCHOR.source_grid(dict(members[0],raster_type=2),10,.25,{}),'contradictory Area declaration',checks)
    expect_hold(lambda:ANCHOR.source_grid(dict(members[0],format='copernicus_point_tiff_zip'),10,.25,{}),'Area cannot masquerade as legacy Point',checks)
    for key,label in ((34264,'unsupported transform matrix'),(34735,'missing GeoKey registration')):
        bad=dict(tags)
        if key==34264:bad[key]=tuple(np.eye(4).ravel())
        else:bad.pop(key)
        expect_hold(lambda b=bad:ANCHOR.geotiff_sample_geometry(b,(512,512)),label,checks)
    for row in refs[:2]:
        old,_=PARENT.source_grid(row,50,.25,{})
        new,_=ANCHOR.source_grid(row,50,.25,{})
        assert np.array_equal(old,new)
    checks.append({'case':'actual retained Point-source sampled arrays bit-exact against parent','passed':True})
    gis_path=Path(cfg['fine_gis_manifest']);gis=json.loads(gis_path.read_text(encoding='utf-8'))
    gis_archive=gis_path.with_name('fine_gis_raw.zip')
    assert PV.sha256(gis_archive)==gis['archive_sha256']
    for row in gis['assets']:
        source={'id':row['id'],'format':'geographic_geotiff_zip','raster_type':row['geo_keys']['1025'],
                'path':str(gis_archive.resolve()),'sha256':gis['archive_sha256'],
                'member':row['member'],'member_sha256':row['sha256'],'centre_wgs84':row['centre_wgs84'],
                'provider':row['provider'],'lineage_id':row['lineage_id'],
                'vertical_datum':'UNKNOWN; local mosaic/datum qualification pending'}
        _,geometry=ANCHOR.source_grid(source,50,.25,{})
        # Independent expectation from the service bbox, not our TIFF helper.
        west,south,east,north=row['bbox_wgs84'];h,w=row['shape']
        sx=(east-west)/w;sy=(north-south)/h
        expected=[west+sx/2,south+sy/2,east-sx/2,north-sy/2]
        assert np.allclose(geometry['sample_centre_bounds_wgs84'],expected,rtol=0,atol=1e-10)
        assert np.allclose(geometry['cell_footprint_bounds_wgs84'],row['bbox_wgs84'],rtol=0,atol=1e-10)
        assert geometry['native_accuracy_qualified'] is False
        refs.append(source)
    checks.append({'case':'two actual Area exports match independently computed bbox/sample-centre bounds','passed':True})
'''


def render():
    pins={'c1_dem_anchors_v3.py':'c3d0f4c50f057ee91a3077f89eea27e7683b95a64276ee621dea21edfb98eecd',
          's13_complete_v8.py':'8672b0f48814f080a115bad5d585da7a42c8b29c80086d506358818811c09d4d',
          'c1_s12_medium_chain_v46.py':'cfa6468bd09b6c4aaca6afb23a1599ddf69c6c2dc192cea9588a6eec133eae5b',
          '_scratch/earth_comparator_check_20261031.py':'394206741c0b1c915540045097d211a5fb6b1e9c54f510ff28fd9800a0ab1893'}
    src={}
    for name,digest in pins.items():
        raw=(HERE/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('changed parent '+name)
        src[name]=raw.decode('utf-8')
    anchor=src['c1_dem_anchors_v3.py']
    anchor=anchor.replace('def source_grid(record,',GEOMETRY+'def source_grid(record,',1)
    anchor=anchor.replace("if record['format'] == 'copernicus_point_tiff_zip':",
                          "if record['format'] in ('copernicus_point_tiff_zip','geographic_geotiff_zip'):")
    start=anchor.index('            scale = tuple(tags[33550])')
    stop=anchor.index("            z = np.asarray(im, dtype=np.float64)",start)
    anchor=anchor[:start]+'''            declared=2 if record['format']=='copernicus_point_tiff_zip' else record.get('raster_type')
            _need(declared in (1,2), 'explicit declared raster registration required')
            registration=geotiff_sample_geometry(tags,(im.height,im.width),declared)
            scale=registration['scale'];west,north=registration['first_sample_lon_lat']
'''+anchor[stop:]
    anchor=anchor.replace('y = (tie[4]-latitude)/scale[1]; x = (longitude-tie[3])/scale[0]',
                          'y = (north-latitude)/scale[1]; x = (longitude-west)/scale[0]')
    start=anchor.index("        geo={'kind':'Earth WGS84 point samples'")
    stop=anchor.index("    elif record['format'] == 'cearoi_native_npy':",start)
    anchor=anchor[:start]+'''        geo={'kind':'Earth WGS84 raster samples',
             'source_grid_spacing_km_at_centre':[dy,dx], 'source_shape':list(z.shape),
             'registration':registration,
             'sample_centre_bounds_wgs84':registration['sample_centre_bounds_wgs84'],
             'cell_footprint_bounds_wgs84':registration['cell_footprint_bounds_wgs84'],
             'point_registration':registration['raster_type']==2,
             'native_vertical_datum':record.get('vertical_datum','UNKNOWN'),
             'vertical_datum_verified_from_source':False,
             'native_accuracy_qualified':False,
             'source_spacing_is_not_native_accuracy':True}
'''+anchor[stop:]
    anchor=anchor.replace("        sigma = [.5*np.sqrt", "        _need(step_km >= max(dy,dx), 'source grid cannot prove finer sampled detail')\n        sigma = [.5*np.sqrt",1)
    complete=src['s13_complete_v8.py'].replace('c1_dem_anchors_v3.py','c1_dem_anchors_v4.py')
    runner=src['c1_s12_medium_chain_v46.py'].replace('import s13_complete_v8 as COMPLETE','import s13_complete_v9 as COMPLETE')
    check=src['_scratch/earth_comparator_check_20261031.py']
    check=check.replace("    model={}\n",CHECKS+"\n    model={}\n",1)
    check=check.replace("str(work/'nc')","cfg.get('cache_path',str(work/'nc'))")
    check=check.replace("'render':True}","'render':False}")
    result={'c1_dem_anchors_v4.py':anchor,'s13_complete_v9.py':complete,'c1_s12_medium_chain_v47.py':runner,
            '_scratch/earth_comparator_check_20261031_v2.py':check}
    for name,data in result.items():ast.parse(data,filename=name)
    return {name:data.encode('utf-8') for name,data in result.items()}


if __name__=='__main__':
    for name,data in render().items():
        target=HERE/name
        if target.exists():
            if target.read_bytes()!=data:raise SystemExit('refuse different installed '+name)
        else:
            with target.open('xb') as f:f.write(data)
        print(name,hashlib.sha256(data).hexdigest())
