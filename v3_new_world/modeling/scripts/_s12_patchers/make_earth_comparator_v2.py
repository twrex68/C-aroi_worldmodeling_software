"""REUSE CHECK: extend anchors v1, F5 v1, completion v6 and runner v44.

31 October catalog/source search: existing anchors only accept 30-arcsecond ETOPO
and use asserted scalar geometry; completion expects an unproduced comparison.
Their next versions read actual sources and execute resumable saved comparisons.
This increment is diagnostic, not Earth-bank or terrain-shaping qualification.
All terrain subclasses still need 6–12 qualified varied Earth examples as adapted
seeds and final comparators; final terrain retains 250 m data. No exact copies.
"""
from pathlib import Path
import ast
import hashlib

HERE = Path(__file__).resolve().parents[1]

METRICS = r'''


def physical_diagnostics(z, spacing_km, collar_km=15.0):
    """Descriptive measurements, never universal morphological acceptance.

    Reuse F5's Gaussian-quarter-wavelength convention and E4 raw D8 kernels.
    Channels use geometric area, not Stage F's runoff-weighted accumulation.
    Boundary terminals are censored: no cropped catchment is certified complete.
    """
    z = np.asarray(z, dtype=np.float64)
    dy, dx = map(float, spacing_km)
    if z.ndim != 2 or min(z.shape) < 5 or z.size > 3_000_000:
        raise ValueError('unsupported diagnostic raster size')
    if not np.isfinite(z).all() or min(dy, dx) <= 0:
        raise ValueError('nonfinite terrain or invalid physical spacing')
    h, w = z.shape
    yy = (np.arange(h) + .5) * dy
    xx = (np.arange(w) + .5) * dx
    core = ((yy[:, None] >= collar_km) & (yy[:, None] <= h*dy-collar_km)
            & (xx[None, :] >= collar_km) & (xx[None, :] <= w*dx-collar_km))
    if core.sum() < 16:
        raise ValueError('insufficient complete measurement collar')
    gy, gx = np.gradient(z, dy*1000, dx*1000)
    slope = np.degrees(np.arctan(np.hypot(gy, gx)))
    # Explicit metric sigma, not pixel smoothing; Laplacian units m/km^2.
    smoothed = ndimage.gaussian_filter(z, (1.0/dy, 1.0/dx))
    cy, cx = np.gradient(smoothed, dy, dx)
    curvature = np.gradient(cy, dy, axis=0) + np.gradient(cx, dx, axis=1)
    bands = {}
    for lo, hi in ((1, 3), (3, 6), (6, 15)):
        if lo < 2.4 * max(dy, dx):
            continue  # do not report a pixel-floor band as resolved detail
        a = ndimage.gaussian_filter(z, (lo/dy/4, lo/dx/4))
        b = ndimage.gaussian_filter(z, (hi/dy/4, hi/dx/4))
        bands[f'{lo}-{hi}km'] = float((a-b)[core].std())
    geom = E4.geom_from_rows(dy, dx, None, h, w)
    boundary = np.zeros(z.shape, bool)
    boundary[[0,-1], :] = True; boundary[:, [0,-1]] = True
    args = [np.ascontiguousarray(geom[k], np.float32).ravel()
            for k in ('gyy','gxy','gyx','gxx')]
    recv, distance = E4.steepest_receivers(z.ravel(), boundary.ravel(), *args, h, w, False)
    order = np.argsort(z.ravel(), kind='stable').astype(np.int32)
    acc = np.zeros(z.size, np.float64)
    E4.accumulate_area(order, recv, np.full(z.size, dy*dx), acc)
    core_flat = core.ravel()
    destination_inside = np.zeros(z.size, bool)
    valid = recv >= 0
    destination_inside[valid] = core_flat[recv[valid]]
    # Full edges with both endpoints in core, not channel-cell-count * one step.
    networks = {}
    for threshold in (.25, 1., 4., 16., 40.):
        channels = acc >= threshold
        edges = valid & core_flat & destination_inside & channels
        donors = np.zeros(z.size, np.int32)
        np.add.at(donors, recv[edges], 1)
        networks[str(threshold)] = {
            'edge_length_km': float(distance[edges].sum(dtype=np.float64)/1000),
            'density_km_per_km2': float(distance[edges].sum(dtype=np.float64)/1000/(core.sum()*dy*dx)),
            'junctions_with_two_core_channel_donors': int(((donors >= 2) & core_flat & channels).sum()),
            'channel_core_cells': int((channels & core_flat).sum())}
    n10 = (max(3, round(10/dy)) | 1, max(3, round(10/dx)) | 1)
    relief = ndimage.maximum_filter(z, size=n10) - ndimage.minimum_filter(z, size=n10)
    return {'shape': list(z.shape), 'spacing_km': [dy,dx], 'core_cells': int(core.sum()),
        'collar_km': collar_km, 'slope_deg_p10_p50_p90': np.percentile(slope[core], [10,50,90]).tolist(),
        'laplacian_1km_m_per_km2_p10_p50_p90': np.percentile(curvature[core],[10,50,90]).tolist(),
        'local_relief_10km_m_p10_p50_p90': np.percentile(relief[core],[10,50,90]).tolist(),
        'gaussian_quarter_wavelength_band_rms_m': bands,
        'raw_network_by_geometric_area_km2': networks,
        'raw_nonboundary_terminal_core_cells': int(((recv < 0) & core_flat).sum()),
        'network_context': 'CENSORED at raster edges; no fill, no flat routing, no prescribed-outlet proof',
        'morphology_accepted': False}
'''

ANCHORS = r'''

# Read actual DEM bytes/geometry. Discovery is kept distinct from a qualified
# 6–12-example bank PER subclass. High-resolution source imagery and process
# interpretation remain mandatory before ANY terrain shaping or acceptance.
import hashlib
import io
import os
import sys
import zipfile
import cearoi_f5_metrics_v2 as F5V2
import cearoi_s12_sheet_geom_v1 as SHEET
import cearoi_metric_v1 as PLANET
import cearoi_provenance_v1 as PROV


def _need(value, message):
    if not value:
        raise ValueError('COMPARISON HOLD: ' + message)


def _checked_asset(record, cache):
    p = Path(record['path'])
    _need(p.is_absolute() and p.is_file(), 'absolute existing source required')
    identity = str(p.resolve())
    if identity not in cache:
        cache[identity] = PROV.sha256(p)
    _need(cache[identity] == record['sha256'], 'changed source: ' + identity)
    return p


def _grid(size_km, step_km):
    _need(np.isfinite([size_km,step_km]).all() and size_km > 0 and step_km > 0, 'invalid grid')
    count = round(size_km / step_km)
    _need(count >= 5 and count*count <= 3_000_000 and abs(count*step_km-size_km)<1e-8,
          'physical extent must be exactly divisible by spacing within bounded size')
    a = (np.arange(count)+.5)*step_km-size_km/2
    return np.meshgrid(-a, a, indexing='ij')  # northing, easting; north-up rows


def source_grid(record, size_km, step_km, cache):
    """Centred local metric frame; record sampled coordinates and distortion.

    PixelIsPoint tiepoint is a sample centre, never shifted by half a pixel.
    A metric frame is only a diagnostic view; no terrain source is rewritten.
    """
    path = _checked_asset(record, cache)
    northing, easting = _grid(size_km, step_km)
    if record['format'] == 'copernicus_point_tiff_zip':
        with zipfile.ZipFile(path) as archive:
            infos = [i for i in archive.infolist() if i.filename == record['member']]
            _need(len(infos)==1 and infos[0].file_size <= 256*2**20, 'ambiguous or oversized ZIP member')
            data = archive.read(infos[0])
        _need(hashlib.sha256(data).hexdigest() == record['member_sha256'], 'changed DEM member')
        with Image.open(io.BytesIO(data)) as im:
            _need(im.format == 'TIFF', 'not TIFF')
            tags = im.tag_v2
            scale = tuple(tags[33550]); tie = tuple(tags[33922]); keys = tuple(tags[34735])
            _need(len(keys) == 4+4*keys[3], 'malformed GeoKey directory')
            decoded = {keys[i]: keys[i+3] for i in range(4,len(keys),4) if keys[i+1]==0 and keys[i+2]==1}
            _need(decoded.get(1025)==2 and decoded.get(2048)==4326, 'requires Point WGS84 georeferencing')
            _need(tie[:3] == (0.,0.,0.) and len(tie)==6 and min(scale[:2])>0, 'unsupported GeoTIFF transform')
            z = np.asarray(im, dtype=np.float64)
            nodata = str(tags.get(42113, '')).strip('\x00')
        _need(z.ndim==2 and z.size<=20_000_000 and np.isfinite(z).all(), 'invalid or oversized DEM')
        if nodata:
            _need(not np.any(z == float(nodata)), 'nodata requires a separately qualified valid-footprint mask')
        lat0, lon0 = map(float, record['centre_wgs84'])
        _need(-90 < lat0 < 90 and -180 <= lon0 <= 180, 'invalid Earth centre')
        latitude = lat0 + northing/KM_PER_DEG_EARTH
        longitude = lon0 + easting/(KM_PER_DEG_EARTH*np.cos(np.radians(lat0)))
        y = (tie[4]-latitude)/scale[1]; x = (longitude-tie[3])/scale[0]
        dy = scale[1]*KM_PER_DEG_EARTH
        dx = scale[0]*KM_PER_DEG_EARTH*np.cos(np.radians(lat0))
        sigma = [.5*np.sqrt(max((step_km/v)**2-1,0)) for v in (dy,dx)]
        margin_y, margin_x = [int(np.ceil(4*s))+2 for s in sigma]
        _need(y.min()>=margin_y and y.max()<=z.shape[0]-1-margin_y
              and x.min()>=margin_x and x.max()<=z.shape[1]-1-margin_x, 'incomplete antialias support')
        # Process only source support plus the complete Gaussian/interpolation collar.
        y0=max(0,int(np.floor(y.min()))-margin_y); y1=min(z.shape[0],int(np.ceil(y.max()))+margin_y+1)
        x0=max(0,int(np.floor(x.min()))-margin_x); x1=min(z.shape[1],int(np.ceil(x.max()))+margin_x+1)
        filtered=ndimage.gaussian_filter(z[y0:y1,x0:x1],sigma)
        result=ndimage.map_coordinates(filtered,[y-y0,x-x0],order=1,mode='nearest')
        geo={'kind':'Earth WGS84 point samples', 'native_spacing_km_at_centre':[dy,dx],
             'source_shape':list(z.shape), 'sample_centre_bounds_wgs84':[
                 tie[3],tie[4]-(z.shape[0]-1)*scale[1],tie[3]+(z.shape[1]-1)*scale[0],tie[4]],
             'point_registration':True, 'raster_bounds_are_not_cell_footprints':True,
             'native_vertical_datum':record.get('vertical_datum','UNKNOWN'),
             'vertical_datum_verified_from_source':False}
    elif record['format'] == 'cearoi_native_npy':
        z=np.load(path,mmap_mode='r',allow_pickle=False)
        _need(z.ndim==2 and z.dtype.kind=='f', 'unsupported native array')
        geom=SHEET.sheet_geom(record['slug'],*z.shape)
        _need(geom.kind=='affine','polar reprojection needs explicit qualification')
        _need(PROV.sha256(Path(geom.source))==record['geometry_sha256'],'changed geometry registration')
        cy,cx=map(float,record['centre_yx'])
        lat0,lon0=map(float,geom.latlon(cy,cx))
        lat_y,lon_y=map(float,geom.latlon(cy+1,cx));lat_x,lon_x=map(float,geom.latlon(cy,cx+1))
        wrap=lambda value:(value+180)%360-180
        matrix=np.array([[lat_y-lat0,lat_x-lat0],[wrap(lon_y-lon0),wrap(lon_x-lon0)]])
        latitude=lat0+northing/PLANET.KM_PER_DEG
        longitude=lon0+easting/(PLANET.KM_PER_DEG*np.cos(np.radians(lat0)))
        iy,ix=np.linalg.solve(matrix,np.array([(latitude-lat0).ravel(),(longitude-lon0).ravel()]))
        y=iy.reshape(latitude.shape)+cy;x=ix.reshape(latitude.shape)+cx
        native_steps=geom.step_at(cy,cx)
        # Native terrain is NEVER advertised as having gained resolution by interpolation.
        _need(step_km >= max(native_steps), 'native coarse terrain cannot be a 250 m fidelity comparator')
        _need(y.min()>=2 and y.max()<=z.shape[0]-3 and x.min()>=2 and x.max()<=z.shape[1]-3,
              'source window extends beyond native frame')
        y0=int(np.floor(y.min()))-2;y1=int(np.ceil(y.max()))+3
        x0=int(np.floor(x.min()))-2;x1=int(np.ceil(x.max()))+3
        patch=np.asarray(z[y0:y1,x0:x1],dtype=np.float64)
        _need(np.isfinite(patch).all(),'nonfinite model patch')
        # At near-native diagnostic spacing use linear sampling; explicitly not a
        # broad-coarsening filter or a physical-detail synthesis method.
        _need(step_km <= 1.5*min(native_steps), 'native downsampling ratio needs a qualified antialias transform')
        result=ndimage.map_coordinates(patch,[y-y0,x-x0],order=1,mode='nearest')
        geo={'kind':'Cearoi registered affine native array','source_shape':list(z.shape),
             'native_spacing_km_at_centre':list(native_steps), 'source_centre_yx':[cy,cx],
             'geometry_sha256':record['geometry_sha256'],
             'sampling':'linear diagnostic view at near-native spacing; no new detail'}
    else:
        raise ValueError('COMPARISON HOLD: unknown raster format')
    _need(np.isfinite(result).all(),'nonfinite resampled view')
    distortion=np.cos(np.radians(latitude))/np.cos(np.radians(lat0))-1
    geo.update(centre_latlon=[lat0,lon0], support_km=[size_km,size_km],spacing_km=[step_km,step_km],
               sampled_centre_bounds=[float(longitude.min()),float(latitude.min()),float(longitude.max()),float(latitude.max())],
               local_east_scale_relative_error_min_max=[float(distortion.min()),float(distortion.max())])
    return result,geo


def comparison_task(task_path, report_path, phase):
    """Execute actual saved-array measurements; no asserted metric dictionaries.

    Only discovery comparisons are admitted in this increment. A production
    bank cannot become qualified by relabelling these mixed discovery examples.
    """
    task_path=Path(task_path).resolve(strict=True); report_path=Path(report_path)
    task=json.loads(task_path.read_text(encoding='utf-8'))
    _need(task.get('schema')=='earth-saved-comparison-v2','unsupported comparison task')
    _need(task.get('scope')=='discovery-readback-only','qualified shaping banks not implemented yet')
    _need(phase in ('before','after'),'unknown comparison phase')
    _need(not report_path.exists(),'comparison output must be fresh')
    rows=task['references']+([task['terrain'][phase]] if task['terrain'][phase] else [])
    _need(1 <= len(task['references']) <= 12,'bounded reference list required')
    _need(len({r['id'] for r in rows})==len(rows),'duplicate source identities')
    _need(len({(r['sha256'],r.get('member_sha256')) for r in task['references']})==len(task['references']),
          'duplicated reference bytes')
    cache={};records=[];tiles=[]
    step=float(task['spacing_km']);size=float(task['support_km'])
    for row in rows:
        z,geo=source_grid(row,size,step,cache)
        metrics=F5V2.physical_diagnostics(z,(step,step),float(task['collar_km']))
        records.append({'id':row['id'],'source':row,'geometry':geo,'metrics':metrics})
        if task.get('render'):
            tiles.append((row['id'],z,geo))
    code={str(p.resolve()):PROV.sha256(p) for p in [Path(__file__),*PROV.local_imports(Path(__file__))]}
    output={'schema':'earth-comparison-readback-v2','phase':phase,'scope':task['scope'],
            'task_sha256':PROV.sha256(task_path),'source_hashes':cache,'code_hashes':code,
            'records':records,'calculation_completed':True,'shaping_admitted':False,
            'status':'DISCOVERY_COMPARISON_ONLY_NOT_MORPHOLOGY_ACCEPTANCE',
            'limitations':['Mixed candidate subclasses, not 6–12 qualified examples per subclass.',
                          'DSM land cover, scientific imagery and geological qualification remain outstanding.',
                          'Raw D8 has unresolved flats and truncated boundary catchments.',
                          'Local metric frame distortion is reported; no global projection assumed.',
                          'No donor structures are yet consumed by the shaping calculation.']}
    report_path.parent.mkdir(parents=True,exist_ok=True)
    if tiles:
        # Large fixed-light small multiples; each has exact coordinates and scale.
        cell=460;header=130;cols=3;rows_n=(len(tiles)+cols-1)//cols
        canvas=Image.new('RGB',(cols*cell,header+rows_n*(cell+82)),(247,248,250))
        draw=ImageDraw.Draw(canvas)
        font=__import__('PIL.ImageFont',fromlist=['ImageFont']).truetype('C:/Windows/Fonts/arial.ttf',20)
        small=__import__('PIL.ImageFont',fromlist=['ImageFont']).truetype('C:/Windows/Fonts/arial.ttf',16)
        draw.text((20,15),f'Saved {phase} comparison — {size:g} km square / {step:g} km grid / fixed 2x light relief',font=font,fill='black')
        draw.text((20,48),'DISCOVERY ONLY: mixed landforms, unqualified DSM, cropped drainage; no morphology acceptance.',font=small,fill='black')
        draw.text((20,76),'Question: which structural differences persist on matched physical support? North up; scale bars 10 km.',font=small,fill='black')
        for i,(label,z,geo) in enumerate(tiles):
            left=(i%cols)*cell+10;top=header+(i//cols)*(cell+82)
            rgb=Image.fromarray(RD.render(z,step,exag=2.)).resize((cell-20,cell-20),Image.Resampling.NEAREST)
            canvas.paste(rgb,(left,top+66))
            draw.text((left,top),label,font=font,fill='black')
            lat,lon=geo['centre_latlon']
            draw.text((left,top+26),f'centre {lat:.4f}, {lon:.4f} | exact bounds in readback',font=small,fill='black')
            draw.text((left,top+46),f'{size:g} x {size:g} km; N up; {z.shape[0]} x {z.shape[1]} cells',font=small,fill='black')
            end=left+15+int((cell-20)*10/size);by=top+66+cell-35
            draw.line((left+15,by,end,by),fill='black',width=3)
        image_path=report_path.with_suffix('.png')
        _need(not image_path.exists(),'existing comparison image')
        canvas.save(image_path)
        output['comparison_image']={'path':str(image_path.resolve()),'sha256':PROV.sha256(image_path)}
    # Verify unchanged inputs after reading; no cached digest hides a mid-run edit.
    for name,digest in cache.items():
        _need(PROV.sha256(Path(name))==digest,'source changed during comparison')
    temp=report_path.with_suffix(report_path.suffix+'.tmp')
    _need(not temp.exists(),'interrupted write retained; use explicit recovery')
    with temp.open('x',encoding='utf-8') as f:
        json.dump(output,f,indent=2);f.flush();os.fsync(f.fileno())
    os.replace(temp,report_path)
    print(str(report_path),flush=True)
    return output


_legacy_main = main
def main():
    if '--comparison-task' not in sys.argv:
        return _legacy_main()
    ap=argparse.ArgumentParser()
    ap.add_argument('--comparison-task',required=True)
    ap.add_argument('--phase',choices=('before','after'),required=True)
    ap.add_argument('--report',required=True)
    a=ap.parse_args()
    comparison_task(a.comparison_task,a.report,a.phase)
'''

COMPLETION = r'''


def validate_comparison_readback(report_path, task_path, phase):
    """Independent saved-receipt identity/coverage checks, not scientific approval."""
    report_path=Path(report_path);task_path=Path(task_path)
    rec=json.loads(report_path.read_text(encoding='utf-8'))
    task=json.loads(task_path.read_text(encoding='utf-8'))
    if (rec.get('schema')!='earth-comparison-readback-v2' or rec.get('phase')!=phase
        or rec.get('task_sha256')!=sha256_file(task_path)
        or rec.get('scope')!='discovery-readback-only' or rec.get('shaping_admitted') is not False):
        raise ValueError('comparison receipt identity/scope mismatch')
    expected=task['references']+([task['terrain'][phase]] if task['terrain'][phase] else [])
    if [r['source'] for r in rec['records']]!=expected or rec.get('calculation_completed') is not True:
        raise ValueError('comparison omitted or substituted source')
    source_paths={str(Path(r['path']).resolve()):r['sha256'] for r in expected}
    if rec.get('source_hashes')!=source_paths:
        raise ValueError('comparison source closure mismatch')
    for group in ('source_hashes','code_hashes'):
        if not rec.get(group):raise ValueError('empty comparison closure')
        for name,digest in rec[group].items():
            if sha256_file(name)!=digest:raise ValueError('stale comparison '+name)
    for row in rec['records']:
        geo=row['geometry'];m=row['metrics']
        if geo['support_km']!=[task['support_km']]*2 or geo['spacing_km']!=[task['spacing_km']]*2:
            raise ValueError('mismatched physical comparison support')
        if m['spacing_km']!=geo['spacing_km'] or m.get('morphology_accepted') is not False:
            raise ValueError('unqualified metrics or acceptance assertion')
    if task.get('render'):
        image=rec['comparison_image']
        if sha256_file(image['path'])!=image['sha256']:raise ValueError('changed comparison image')
    return rec


def execute_saved_comparisons(task_path, output, *, stop_after_before=False):
    """Resumable real comparator invocation; cannot execute a terrain producer.

    PENDING_COMPARISON is retained on interruption or failure. A ready comparison
    is not COMPLETE terrain and never creates terrain COMPLETE/ACCEPTANCE records.
    """
    import subprocess
    import sys
    import cearoi_provenance_v1 as PV
    task_path=Path(task_path).resolve(strict=True);output=Path(output).resolve()
    task=json.loads(task_path.read_text(encoding='utf-8'))
    if task.get('scope')!='discovery-readback-only' or task.get('schema')!='earth-saved-comparison-v2':
        raise ValueError('qualified shaping workflow remains held')
    tool=Path(__file__).with_name('c1_dem_anchors_v2.py')
    code={str(p.resolve()):sha256_file(p) for p in [tool,Path(__file__),*PV.local_imports(tool)]}
    identity={'task_path':str(task_path),'task_sha256':sha256_file(task_path),'code_hashes':code}
    pending=output/'PENDING_COMPARISON.json'
    if output.exists():
        if not pending.is_file() or json.loads(pending.read_text())!=identity:
            raise ValueError('retained work belongs to different command/input/code')
    else:
        output.mkdir()
        _atomic_write_json(pending,identity)
    for phase in ('before','after'):
        report=output/(phase+'.json')
        if report.exists():
            validate_comparison_readback(report,task_path,phase)
        else:
            command=[sys.executable,'-B',str(tool),'--comparison-task',str(task_path),
                     '--phase',phase,'--report',str(report)]
            result=subprocess.run(command,cwd=tool.parent)
            if result.returncode:
                raise RuntimeError('comparison failed; retained PENDING_COMPARISON, no terrain COMPLETE')
            validate_comparison_readback(report,task_path,phase)
        if phase=='before' and stop_after_before:
            return 'PENDING_COMPARISON'
    final=output/'COMPARISON_READBACK.json'
    receipt={'schema':'saved-comparison-cycle-v1','identity':identity,'status':'READY_FOR_REVIEW',
             'terrain_complete':False,'shaping_admitted':False,
             'reports':{p:sha256_file(output/(p+'.json')) for p in ('before','after')}}
    if final.exists():
        if json.loads(final.read_text())!=receipt:raise ValueError('changed saved comparison cycle')
    else:
        _atomic_write_json(final,receipt)
    return 'READY_FOR_REVIEW'
'''


def render():
    pins={
        'cearoi_f5_metrics_v1.py':'850c618e5dd671d4f1a5ecf2137b4854f441d87832ea253ccf5748faf007f6af',
        'c1_dem_anchors_v1.py':'310bed564e136fda1c70aad4bf303bf846422e19aed6b88e6f9524baeb29e827',
        's13_complete_v6.py':'e68761af62d7d4c67628353e01fb7c77a3357e21f02bfeaec5491c6a80ae4ae2',
        'c1_s12_medium_chain_v44.py':'80857cb22656cf7f400072a9fe8ca75e6005040df622fcdb066c17a6abd47483'}
    parents={}
    for name,digest in pins.items():
        raw=(HERE/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('changed frozen parent '+name)
        parents[name]=raw.decode('utf-8').replace('\r\n','\n')
    anchors=parents['c1_dem_anchors_v1.py']
    marker='if __name__ == "__main__":\n    main()'
    if anchors.count(marker)!=1:raise ValueError('anchor CLI changed')
    runner=parents['c1_s12_medium_chain_v44.py']
    runner=runner.replace('import s13_complete_v6 as COMPLETE','import s13_complete_v7 as COMPLETE')
    # Old scientific paths remain held; only the explicitly read-only path bypasses
    # the early CLI hold. No producer enable bit, legacy fallback or receipt bypass.
    runner=runner.replace('if __name__ == "__main__":\n    _require_qualified_earth_workflow()',
        'if __name__ == "__main__" and "--compare-saved" not in sys.argv:\n    _require_qualified_earth_workflow()',1)
    old='if __name__ == "__main__":\n    if "--downstream-review" in sys.argv: _downstream_review()\n    else: main()'
    new='''if __name__ == "__main__":
    if "--compare-saved" in sys.argv:
        ap=argparse.ArgumentParser()
        ap.add_argument('--compare-saved',required=True)
        ap.add_argument('--out',required=True)
        ap.add_argument('--stop-after-before',action='store_true')
        a=ap.parse_args()
        print(COMPLETE.execute_saved_comparisons(a.compare_saved,a.out,stop_after_before=a.stop_after_before))
    elif "--downstream-review" in sys.argv: _downstream_review()
    else: main()'''
    if runner.count(old)!=1:raise ValueError('runner CLI changed')
    result={
        'cearoi_f5_metrics_v2.py':parents['cearoi_f5_metrics_v1.py']+METRICS,
        'c1_dem_anchors_v2.py':anchors.replace(marker,ANCHORS+'\n\n'+marker),
        's13_complete_v7.py':parents['s13_complete_v6.py']+COMPLETION,
        'c1_s12_medium_chain_v45.py':runner.replace(old,new)}
    for name,source in result.items():ast.parse(source,filename=name)
    return {name:source.encode('utf-8') for name,source in result.items()}


if __name__=='__main__':
    for name,data in render().items():
        path=HERE/name
        if path.exists():
            if path.read_bytes()!=data:raise SystemExit('refuse different installed '+name)
        else:
            with path.open('xb') as f:f.write(data)
        print(name,hashlib.sha256(data).hexdigest())
