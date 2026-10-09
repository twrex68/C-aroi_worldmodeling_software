"""Package verified pilot files for application acceptance on another machine."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import zipfile


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def write_json(path, value):
    with path.open('x', encoding='utf-8') as f:
        json.dump(value, f, indent=2, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--zip', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    archive = args.zip.resolve()
    if archive.exists():
        raise FileExistsError(archive)
    validation = json.loads((out/'VALIDATION.json').read_text(encoding='utf-8'))
    manifest = json.loads((out/'PRODUCT_MANIFEST.json').read_text(encoding='utf-8'))
    if not validation['programmatic_passed']:
        raise ValueError('The programmatic conversion has not passed')
    for product in manifest['products']:
        if digest(Path(product['path'])) != product['sha256']:
            raise ValueError('A verified raster changed before packaging')
    max_error = max([r['coordinate_error_m'] for r in validation['rasters']] +
                    [r['max_error_m'] for r in validation['source_geometry_checks'].values()])
    tests = [
        {'id':'source_values', 'expected':'Identify the source pixel centres and values in CONTROL_POINTS.csv; display rounding may differ, stored values must not.'},
        {'id':'custom_sphere', 'expected':'Radius 10512070 m; an equatorial degree is 183470.23270012033 m, within 1 m. Use the Cearoi ellipsoid.'},
        {'id':'polar_frame', 'expected':'Polnaria uses south-polar azimuthal equidistant, origin -90 latitude / 0 longitude. Verify control points and unmirrored placement.'},
        {'id':'rotation_and_caps', 'expected':'Maris retains rotation; Kal Torith north-tip land is above 84.375 N. Neither is clipped to the master frame.'},
        {'id':'longitude_seam', 'expected':'Sironia seam coordinates are continuous across 360 E; its marine placeholders are all masked. Test equivalent longitudes at 0 E.'},
        {'id':'masks_and_signs', 'expected':'Native marine zeros are masked by class; real negative land and synthetic valid zero remain visible. Owner codes 254/255 remain valid. Lakes are surfaces, not beds.'},
        {'id':'formats', 'expected':'Open ordinary GeoTIFF, cog/maris_terrain_surface_cog.tif, and synthetic_only/SYNTHETIC_bed.tif (BigTIFF). Record unsupported readers.'},
        {'id':'vrt', 'expected':'Open vrt/join.vrt and compare master/tile_join_z_dry.tif. Copy the entire vrt folder and repeat. Record unsupported VRT readers separately.'}
    ]
    write_json(out/'DESKTOP_ACCEPTANCE_TEMPLATE.json', {
        'status':'not_run',
        'instructions':'Save completed results separately with application version, test outcomes and evidence. This template is not acceptance evidence.',
        'applications':{name:{'version':None, 'tests':[dict(t, status='not_run', notes='') for t in tests]}
                        for name in ['QGIS','ArcGIS Pro']}})
    write_json(out/'SUMMARY.json', {
        'created_utc':datetime.now(timezone.utc).isoformat(), 'raster_count':len(manifest['products']),
        'raster_bytes':sum(p['bytes'] for p in manifest['products']),
        'programmatic_passed':True, 'max_conversion_coordinate_error_m':max_error,
        'source_frame_probes':sum(r['samples'] for r in validation['source_geometry_checks'].values()),
        'exported_raster_probes':25*len(manifest['products']),
        'desktop_acceptance':'pending QGIS and ArcGIS Pro', 'production_ready':False,
        'real_bathymetry':'not available in the frozen b1 inputs',
        'review':'REVIEW_v2.png', 'validation':'VALIDATION.json'})
    with (out/'START_HERE.txt').open('x', encoding='utf-8') as f:
        f.write('Cëaroi GIS conversion pilot — verified sample windows, version 2\n\n'
                '99 rasters passed exact source-value and mask read-back. Native terrain arrays are unchanged.\n'
                'Open REVIEW_v2.png for the comparison plate and VALIDATION.json for the evidence.\n'
                'This package contains small sample windows, not complete continent or world maps.\n\n'
                'Unzip the complete folder before opening files. GeoTIFFs contain their own custom CRS;\n'
                'crs/ also supplies WKT2, Esri PRJ and PROJJSON. Use the Cearoi sphere, radius 10512070 m.\n'
                'The raster CRS is not WGS84. No Earth basemap or geoid conversion is appropriate.\n'
                'Preserve vrt/ as a folder so its relative references continue to work.\n'
                'The source paths recorded in provenance refer to the original workstation;\n'
                'those paths are not needed to view these self-contained rasters.\n\n'
                'QGIS and ArcGIS Pro application checks remain pending. Use CONTROL_POINTS.csv and\n'
                'DESKTOP_ACCEPTANCE_TEMPLATE.json to record the installed versions and observations.\n'
                'Neither application was discovered or launched on the pilot workstation.\n\n'
                'The b1 terrain is provisional and carries an upstream water-identity QA failure.\n'
                'Native inland-water values are surfaces, not measured lake beds.\n'
                'synthetic_only/ contains artificial format-test values, never real bathymetry.\n'
                'Do not treat this pilot as production terrain or a completed bathymetric release.\n')
    files = sorted(p for p in out.rglob('*') if p.is_file())
    write_json(out/'PACKAGE_MANIFEST.json', {'files':[{
        'path':p.relative_to(out).as_posix(), 'sha256':digest(p), 'bytes':p.stat().st_size} for p in files]})
    files.append(out/'PACKAGE_MANIFEST.json')
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path in files:
            z.write(path, path.relative_to(out).as_posix())
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError('Archive integrity check failed')
        records = json.loads(z.read('PACKAGE_MANIFEST.json'))['files']
        for r in records:
            if hashlib.sha256(z.read(r['path'])).hexdigest() != r['sha256']:
                raise ValueError('Archive file hash mismatch')
    write_json(archive.with_suffix('.zip.json'), {'archive':str(archive), 'sha256':digest(archive),
               'bytes':archive.stat().st_size, 'files':len(files), 'archive_readback_passed':True})
    print(json.dumps({'archive':str(archive), 'files':len(files), 'bytes':archive.stat().st_size,
                      'coordinate_error_m':max_error, 'verified':True}))


if __name__ == '__main__':
    main()
