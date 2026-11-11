#!/usr/bin/env python3
"""
c1_etopo_windows_v1.py -- Stage A acquisition (R85-1 / ADQ-81): the Earth calibration windows from NOAA ETOPO
2022 (30 arc-second surface elevation, v1), fetched as subsets through NOAA NCEI's public THREDDS OPeNDAP
service (the global file is netCDF-4, which nothing installed here reads; the subset is the same data).

    python c1_etopo_windows_v1.py --out <new generation dir>

Source: https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/30s/30s_surface_elev_netcdf/
        ETOPO_2022_v1_30s_N90W180_surface.nc  (grid: lat[21600] ascending from -90 + 1/240, lon[43200] from
        -180 + 1/240, step 1/120 deg; variable z, float32 metres).
Citation: NOAA National Centers for Environmental Information. 2022: ETOPO 2022 15 Arc-Second Global Relief
        Model. NOAA NCEI. https://doi.org/10.25921/fd45-gt74 (the 30" product is its resampling).
Each window is one family's Earth anchor (architecture §A table + the family recipes of §C). Binary DAP2
(.dods) transfer, XDR big-endian float32, fetched in row chunks; each chunk verified against its declared length.
Outputs: <name>.npz (z float32, lat, lon, _meta) per window + manifest.json (URL, bounds, shape, sha256, stats).
"""
import argparse
import hashlib
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np

BASE = ("https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/30s/30s_surface_elev_netcdf/"
        "ETOPO_2022_v1_30s_N90W180_surface.nc")
STEP = 1.0 / 120.0
NLAT, NLON = 21600, 43200
# name: (family, lat_s, lat_n, lon_w, lon_e)  -- degrees, E positive
WINDOWS = {
    "alps":               ("D01 alpine", 45.0, 48.0, 5.5, 14.5),
    "himalaya_front":     ("D02 himalayan", 26.5, 30.5, 82.0, 89.0),
    "tibet_interior":     ("D02 hinterland shelf", 31.0, 35.0, 85.0, 92.0),
    "southern_alps_nz":   ("D03 cordillera / D15", -45.8, -42.0, 167.8, 172.8),
    "andes_central":      ("D03 cordillera", -35.0, -30.0, -72.0, -68.0),
    "appalachian_vr":     ("D04 trellis", 39.0, 42.0, -80.0, -76.0),
    "allegheny_plateau":  ("D05 dissected uplands", 37.5, 40.0, -82.5, -79.0),
    "basin_and_range":    ("D06 basin-and-range", 36.0, 42.0, -119.0, -114.0),
    "ethiopian_rift":     ("D07 rift highlands", 6.0, 10.5, 36.5, 41.0),
    "colorado_plateau":   ("D08 plateau/escarpment", 35.0, 39.0, -113.0, -108.0),
    "norway_fjords":      ("D15 fjord coast", 59.5, 64.0, 4.5, 10.5),
    "maine_coast":        ("D16 rocky coastal mosaic", 43.5, 45.2, -70.5, -66.8),
    "iceland":            ("volcanic plateau (Mon Alar)", 63.2, 66.6, -24.6, -13.4),
    "hawaii_big_island":  ("volcanic young shield (Titha)", 18.8, 20.4, -156.2, -154.7),
    "reunion":            ("volcanic older shield", -21.5, -20.8, 55.1, 55.9),
    "kauai":              ("volcanic old eroded shield", 21.8, 22.3, -159.85, -159.25),
}
CHUNK_ROWS = 120


def idx_lat(lat):
    return int(round((lat - (-90.0 + STEP / 2)) / STEP))


def idx_lon(lon):
    return int(round((lon - (-180.0 + STEP / 2)) / STEP))


def fetch(i0, i1, j0, j1, tries=4):
    url = f"{BASE}.dods?z.z[{i0}:1:{i1}][{j0}:1:{j1}]"
    for t in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                raw = r.read()
            k = raw.index(b"Data:\n") + 6
            n1 = int.from_bytes(raw[k:k + 4], "big"); n2 = int.from_bytes(raw[k + 4:k + 8], "big")
            n = (i1 - i0 + 1) * (j1 - j0 + 1)
            assert n1 == n2 == n, (n1, n2, n)
            a = np.frombuffer(raw[k + 8:k + 8 + 4 * n], ">f4").astype(np.float32)
            assert a.size == n
            return a.reshape(i1 - i0 + 1, j1 - j0 + 1), url
        except Exception as e:  # network: retry
            print(f"   retry {t + 1}: {e}")
            time.sleep(5 * (t + 1))
    raise RuntimeError(f"failed: {url}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    man = dict(producer=Path(__file__).name, date=str(date.today()), authority="R85-1 (ADQ-81 (a): ETOPO 2022 30\")",
               source=BASE, citation="NOAA NCEI (2022) ETOPO 2022 Global Relief Model, doi:10.25921/fd45-gt74",
               grid=dict(step_deg=STEP, lat0=-90 + STEP / 2, lon0=-180 + STEP / 2), windows={})
    total = 0
    for name, (fam, ls, ln, lw, le) in WINDOWS.items():
        if a.only and name not in a.only:
            continue
        i0, i1 = idx_lat(ls), idx_lat(ln)
        j0, j1 = idx_lon(lw), idx_lon(le)
        assert 0 <= i0 < i1 < NLAT and 0 <= j0 < j1 < NLON
        parts = []
        for r0 in range(i0, i1 + 1, CHUNK_ROWS):
            r1 = min(r0 + CHUNK_ROWS - 1, i1)
            blk, url = fetch(r0, r1, j0, j1)
            parts.append(blk)
        z = np.concatenate(parts, 0)[::-1].copy()          # north-up
        lat = (-90 + STEP / 2 + np.arange(i0, i1 + 1) * STEP)[::-1]
        lon = -180 + STEP / 2 + np.arange(j0, j1 + 1) * STEP
        meta = dict(name=name, family=fam, bounds_deg=dict(lat_s=ls, lat_n=ln, lon_w=lw, lon_e=le),
                    index=dict(lat=[i0, i1], lon=[j0, j1]), shape=list(z.shape), north_up=True,
                    source=BASE, request_pattern=f"{BASE}.dods?z.z[i0:1:i1][{j0}:1:{j1}] in {CHUNK_ROWS}-row chunks")
        f = out / f"{name}.npz"
        np.savez_compressed(f, z=z, lat=lat, lon=lon, _meta=np.array(json.dumps(meta)))
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        st = dict(min=float(z.min()), max=float(z.max()), mean=float(z.mean()),
                  land_frac=float((z > 0).mean()))
        man["windows"][name] = dict(meta, file=f.name, sha256=h, stats={k: round(v, 2) for k, v in st.items()})
        total += z.nbytes
        print(f"{name:20s} {fam:32s} {z.shape} z {st['min']:.0f}..{st['max']:.0f} m  land {st['land_frac']:.2f}")
    man["total_mb_float32"] = round(total / 2 ** 20, 1)
    (out / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(f"done: {len(man['windows'])} windows, {man['total_mb_float32']} MB as float32")




def acquire_reference_catalog():
    import io, os, sys, zipfile
    from PIL import Image
    ap=argparse.ArgumentParser()
    ap.add_argument('--reference-catalog',required=True)
    ap.add_argument('--out',required=True)
    a=ap.parse_args();catalog=Path(a.reference_catalog).resolve()
    cfg=json.loads(catalog.read_text(encoding='utf-8-sig'));out=Path(a.out)
    assert not out.exists() and cfg['purpose']=='reference-discovery-not-terrain'
    assert 6<=len(cfg['examples'])<=12
    out.mkdir();report=dict(schema='earth-reference-discovery-v1',catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
        producer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),examples=[],qualified_reference_bank=False,
        source='https://registry.opendata.aws/copernicus-dem/',native_resolution='1 arc second, nominal 30 m',
        limitation='DSM includes vegetation/buildings. Discovery crops require landform, artifact and scale qualification before seed use.')
    archive=out/'earth_reference_raw.zip'
    total=0
    try:
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
            for sample in cfg['examples']:
                lat,lon=sample['south'],sample['west']
                assert isinstance(lat,int) and isinstance(lon,int) and -60<=lat<60 and -180<=lon<180
                tile=f"Copernicus_DSM_COG_10_{'N' if lat>=0 else 'S'}{abs(lat):02d}_00_{'E' if lon>=0 else 'W'}{abs(lon):03d}_00_DEM"
                url=f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif'
                started=time.monotonic()
                with urllib.request.urlopen(url,timeout=35) as response:
                    data=response.read(80*1024*1024+1)
                assert 0<len(data)<=80*1024*1024
                total+=len(data);assert total<=700*1024*1024
                # Preserve bytes before decode: a reader failure must not discard acquired data.
                bundle.writestr(sample['id']+'.tif',data)
                record=dict(sample,url=url,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),seconds=time.monotonic()-started)
                report['examples'].append(record)
                with Image.open(io.BytesIO(data)) as im:
                    z=np.asarray(im)
                    expected_width=3600 if abs(lat+0.5)<50 else 2400
                    assert z.shape==(3600,expected_width) and z.dtype.kind=='f' and np.isfinite(z).all()
                    record.update(shape=list(z.shape),dtype=str(z.dtype),height_quantiles_m=np.percentile(z,[0,1,50,99,100]).tolist(),
                        model_pixel_scale=list(im.tag_v2.get(33550,())),model_tiepoint=list(im.tag_v2.get(33922,())))
                print(sample['id'],record['height_quantiles_m'],flush=True)
        report['download_complete']=len(report['examples'])==len(cfg['examples'])
    finally:
        report['archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest() if archive.exists() else None
        with (out/'manifest.json').open('x',encoding='utf8') as f:
            json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())




def acquire_fine_gis_catalog():
    """Fine GIS sources, no prescribed legacy dataset or single-vendor bank.

    ALL terrain subclasses need their own 6–12 varied qualified examples, actual
    independent acquisition lineages, imagery and process context before use as
    adapted seeds and final comparators. Never exact-copy Earth features.
    This method only preserves raw discovery assets and explicit limitations.
    """
    import io, os, sys, zipfile
    from PIL import Image
    from urllib.parse import urlparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--fine-gis-catalog',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();catalog=Path(a.fine_gis_catalog);cfg=json.loads(catalog.read_text(encoding='utf-8'))
    out=Path(a.out)
    if out.exists() or cfg.get('purpose')!='fine-gis-discovery-not-terrain':raise ValueError('fresh discovery output required')
    samples=cfg['assets']
    if not 1<=len(samples)<=40:raise ValueError('bounded discovery asset list required')
    ids=[r['id'] for r in samples]
    if len(set(ids))!=len(ids) or any(not all(c.isalnum() or c=='_' for c in key) for key in ids):
        raise ValueError('unsafe or duplicate archive member identity')
    for row in samples:
        if not all(row.get(k) for k in ('provider','lineage_id','source_documentation','license','service_url','export_url','catalog_query_url')):
            raise ValueError('missing independent source provenance')
        if 'etopo' in json.dumps(row).lower():raise ValueError('ETOPO is historical only, not the fine-GIS fidelity source')
    limit=int(cfg['max_download_bytes'])
    if not 0<limit<=512*2**20:raise ValueError('unsupported acquisition cap')
    out.mkdir();total=0;report={'schema':'fine-gis-discovery-v1','producer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'catalog_sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),'assets':[],'qualified_bank':False,
        'policy':'fine GIS from multiple independent source lineages; no ETOPO seed/comparator requirement',
        'limitations':['A service export grid is not evidence of source native/effective resolution.',
                       'Check local source catalogue, datum, artifacts, landform and scientific imagery before seed use.']}
    archive=out/'fine_gis_raw.zip';seen={}
    def fetch(url,max_bytes):
        nonlocal total
        if urlparse(url).scheme!='https':raise ValueError('HTTPS source required')
        with urllib.request.urlopen(url,timeout=45) as response:
            data=response.read(min(max_bytes,limit-total)+1)
        total+=len(data)
        if not data or len(data)>max_bytes or total>limit:raise ValueError('source download cap')
        return data
    try:
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
            for row in samples:
                record=dict(row);report['assets'].append(record);started=time.monotonic()
                for key in ('service_url','catalog_query_url'):
                    url=row[key]
                    if url not in seen:
                        data=fetch(url,8*2**20);name=row['id']+'_'+key+'.json';bundle.writestr(name,data)
                        parsed=json.loads(data)
                        if 'error' in parsed:raise ValueError('source metadata service error: '+str(parsed['error']))
                        seen[url]={'member':name,'sha256':hashlib.sha256(data).hexdigest()}
                    record[key+'_evidence']=seen[url]
                response=fetch(row['export_url'],8*2**20)
                bundle.writestr(row['id']+'_export.json',response)
                export=json.loads(response)
                if 'href' not in export:raise ValueError('elevation export failed: '+str(export))
                if urlparse(export['href']).hostname!=urlparse(row['export_url']).hostname:
                    raise ValueError('unexpected export host')
                data=fetch(export['href'],160*2**20);name=row['id']+'.tif'
                bundle.writestr(name,data)  # retain even if subsequent decoding fails
                record.update(member=name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),export=export)
                with Image.open(io.BytesIO(data)) as im:
                    z=np.asarray(im)
                    if im.format!='TIFF' or z.ndim!=2 or z.dtype.kind!='f' or not np.isfinite(z).all():
                        raise ValueError('not finite single-band floating-point GIS elevation')
                    tags=im.tag_v2
                    if not all(k in tags for k in (33550,33922,34735)):raise ValueError('missing GIS georeferencing')
                    keys=list(tags[34735]);decoded={keys[i]:keys[i+3] for i in range(4,len(keys),4) if keys[i+1]==0 and keys[i+2]==1}
                    if decoded.get(1025) not in (1,2) or decoded.get(2048)!=4326:
                        raise ValueError('export needs explicit WGS84 point/area registration')
                    scale=list(tags[33550]);tie=list(tags[33922]);nodata=str(tags.get(42113,'')).strip('\x00')
                    valid=np.ones(z.shape,bool)
                    if nodata:valid&=z!=float(nodata)
                    if not valid.any():raise ValueError('all nodata')
                    record.update(shape=list(z.shape),dtype=str(z.dtype),model_pixel_scale=scale,model_tiepoint=tie,
                        geo_keys=decoded,nodata=nodata,valid_fraction=float(valid.mean()),
                        height_quantiles_m=np.percentile(z[valid],[0,1,50,99,100]).tolist(),
                        export_spacing_m_at_centre=[scale[1]*111195,scale[0]*111195*np.cos(np.radians(row['centre_wgs84'][0]))],
                        native_source_resolution='requires local source-catalogue qualification; export spacing is not native accuracy')
                record['seconds']=time.monotonic()-started
                print(row['id'],record['shape'],record['export_spacing_m_at_centre'],flush=True)
        report['download_complete']=len(report['assets'])==len(samples) and all('shape' in r for r in report['assets'])
    finally:
        report['download_bytes']=total
        report['archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest() if archive.exists() else None
        with (out/'manifest.json').open('x',encoding='utf-8') as f:
            json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())





def acquire_scientific_imagery():
    """Bounded explicit scientific-context assets, all raw responses retained."""
    import io,os,zipfile
    import xml.etree.ElementTree as ET
    from PIL import Image
    from urllib.parse import urlencode,urlparse
    ap=argparse.ArgumentParser();ap.add_argument('--imagery-catalog',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();catalog=Path(a.imagery_catalog);cfg=json.loads(catalog.read_text(encoding='utf-8'));out=Path(a.out)
    if out.exists() or cfg['purpose']!='scientific-imagery-discovery':raise ValueError('fresh discovery required')
    if not 1<=len(cfg['examples'])<=40:raise ValueError('bounded imagery list required')
    ids=[r['id'] for r in cfg['examples']]
    if len(set(ids))!=len(ids) or any(not k.replace('_','').isalnum() for k in ids):raise ValueError('invalid image identities')
    limit=cfg['max_download_bytes']
    if not 0<limit<=512*2**20:raise ValueError('download ceiling')
    out.mkdir();archive=out/'scientific_imagery_raw.zip';total=0;seen={}
    report={'schema':'scientific-imagery-discovery-v1','assets':[],'qualified_bank':False,
        'catalog_sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),
        'producer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    def fetch(url,maximum):
        nonlocal total
        if urlparse(url).scheme!='https':raise ValueError('HTTPS required')
        with urllib.request.urlopen(url,timeout=35) as response:raw=response.read(min(maximum,limit-total)+1)
        total+=len(raw)
        if not raw or len(raw)>maximum or total>limit:raise ValueError('bounded response exceeded')
        return raw
    try:
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
            for row in cfg['examples']:
                started=time.monotonic();record=dict(row);report['assets'].append(record)
                for kind in ('metadata_url','capabilities_url'):
                    url=row[kind]
                    if url not in seen:
                        raw=fetch(url,16*2**20);name=row['id']+'_'+kind+'.raw';bundle.writestr(name,raw)
                        seen[url]={'member':name,'sha256':hashlib.sha256(raw).hexdigest(),'raw':raw}
                    record[kind+'_evidence']={k:v for k,v in seen[url].items() if k!='raw'}
                root=ET.fromstring(seen[row['capabilities_url']]['raw'])
                local=lambda node:node.tag.rsplit('}',1)[-1]
                layers=[e for e in root.iter() if local(e)=='Layer' and any(local(c)=='Name' and c.text==row['layer'] for c in e)]
                if len(layers)!=1:raise ValueError('requested imagery layer absent or ambiguous')
                layer=layers[0]
                record['layer_metadata']={local(c):c.text for c in layer if local(c) in ('Name','Title','Abstract','Dimension','Extent')}
                time_rows=[c for c in layer if local(c) in ('Dimension','Extent') and c.get('name')=='time' and c.text]
                if not time_rows:raise ValueError('imagery time domain missing')
                times=','.join(c.text for c in time_rows)
                if row['time'] not in times:raise ValueError('requested epoch absent from declared time domain')
                west,south,east,north=row['bbox_wgs84'];width,height=row['size']
                if not (-180<=west<east<=180 and -90<=south<north<=90 and 1<=width<=2048 and 1<=height<=2048):raise ValueError('invalid imagery request extent/size')
                params={'SERVICE':'WMS','VERSION':'1.1.1','REQUEST':'GetMap','SRS':'EPSG:4326','BBOX':','.join(map(str,row['bbox_wgs84'])),
                        'WIDTH':width,'HEIGHT':height,'LAYERS':row['layer'],'STYLES':'','FORMAT':'image/png','TRANSPARENT':'TRUE','TIME':row['time']}
                url=row['service_url']+'?'+urlencode(params);raw=fetch(url,32*2**20)
                member=row['id']+'.png';bundle.writestr(member,raw)
                record.update(url=url,member=member,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
                with Image.open(io.BytesIO(raw)) as im:
                    if im.format!='PNG' or im.size!=(width,height):raise ValueError('wrong imagery response')
                    rgba=np.asarray(im.convert('RGBA'));alpha=rgba[:,:,3]
                    record.update(mode=im.mode,shape=list(rgba.shape),valid_fraction=float((alpha>0).mean()),
                        pixel_rgb_std=rgba[:,:,:3].reshape(-1,3).std(axis=0).tolist())
                    if not np.any(alpha>0):raise ValueError('empty imagery')
                record['seconds']=time.monotonic()-started;print(row['id'],record['valid_fraction'],flush=True)
        report['download_complete']=len(report['assets'])==len(cfg['examples']) and all('shape' in r for r in report['assets'])
    finally:
        report.update(download_bytes=total,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
        with (out/'manifest.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())






def stored_records(stream, allowed, max_asset_bytes):
    """Read only v5's unencrypted, non-ZIP64, CRC-complete stored records.

    A truncated final record is retained in its source, never admitted. A CRC
    error is corruption and blocks recovery instead of silently refetching.
    """
    import struct, zlib
    seen = set()
    while True:
        offset = stream.tell(); header = stream.read(30)
        if len(header) < 30:
            return
        v = struct.unpack('<I5H3I2H', header)
        if v[0] in (0x02014b50, 0x06054b50):
            return
        if v[0] != 0x04034b50 or v[2] != 0 or v[3] != 0:
            raise ValueError('Unsupported recovery ZIP header')
        if v[7] != v[8] or not 0 < v[7] <= max_asset_bytes:
            raise ValueError('Invalid recovery member size')
        name_bytes = stream.read(v[9]); extra = stream.read(v[10])
        if len(name_bytes) != v[9] or len(extra) != v[10]: return
        name = name_bytes.decode('utf-8')
        if name not in allowed or name in seen:
            raise ValueError('Unknown or duplicate recovery identity')
        raw = stream.read(v[7])
        if len(raw) != v[7]: return
        if zlib.crc32(raw) != v[6]: raise ValueError('Recovery CRC mismatch')
        seen.add(name)
        yield name, raw, offset


def verified_windows_response(url, per, evidence, *, request_seconds=30):
    """Use Windows' verified HTTPS client, retaining its response diagnostics.

    Payload byte/time bounds are also enforced by the existing raw importer.
    No retry, insecure switch, credentials or non-HTTPS redirect is enabled.
    """
    import os
    import shutil
    import subprocess
    from email.message import Message
    if type(request_seconds) is not int or not 1 <= request_seconds <= 120:
        raise ValueError('request_seconds must be an integer from 1 to 120')
    exe = shutil.which('curl.exe')
    if not exe: raise RuntimeError('Installed Windows curl.exe required')
    evidence.mkdir()
    version = subprocess.run([exe, '--version'], capture_output=True, timeout=5)
    if version.returncode or b'Schannel' not in version.stdout:
        raise RuntimeError('Windows Schannel TLS backend required')
    body = evidence/'response.bin'
    command = [exe, '--silent', '--show-error', '--fail-with-body', '--location',
               '--proto', '=https', '--proto-redir', '=https', '--connect-timeout', '10',
               '--max-time', str(request_seconds), '--max-filesize', str(per),
               '--output', str(body), '--write-out', '%{json}', url]
    result = subprocess.run(command, capture_output=True, timeout=request_seconds + 5)
    for name, data in [('curl_stats.json', result.stdout), ('curl_stderr.txt', result.stderr)]:
        with (evidence/name).open('xb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
    stats = json.loads(result.stdout)
    status = int(stats['http_code']); headers = Message()
    if stats.get('content_type'): headers['Content-Type'] = stats['content_type']
    if int(stats.get('ssl_verify_result', -1)) != 0:
        raise RuntimeError('Windows HTTPS certificate verification failed')
    if result.returncode or not 200 <= status < 300:
        raise urllib.error.HTTPError(url, status, 'Verified Windows HTTPS request failed: '+str(result.returncode), headers, None)
    if not body.exists() or body.stat().st_size > per:
        raise ValueError('Windows response exceeded declared bound')
    with body.open('r+b') as f: f.flush(); os.fsync(f.fileno())
    class Response:
        def __init__(self):
            self.url=stats['url_effective']; self.code=status; self.headers=headers
            self.stream=body.open('rb')
        def read(self, n): return self.stream.read(n)
        def __enter__(self): return self
        def __exit__(self, *exc): self.stream.close()
    return Response()


def acquire_raw_gis():
    """Recover verified assets with optional pacing and HTTP evidence; never qualify."""
    import math, os, urllib.error, zipfile
    from urllib.parse import urlparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-gis-catalog', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--recover-raw-archive')
    ap.add_argument('--recover-sha256')
    ap.add_argument('--budget-seconds', type=float, default=300)
    ap.add_argument('--raw-pause-seconds', type=float, default=0,
                    help='Minimum pause after a download before the next request (0..120); no retries')
    ap.add_argument('--raw-response-evidence', action='store_true',
                    help='Retain HTTP status and selected public response headers, including Retry-After')
    ap.add_argument('--raw-windows-https', action='store_true', help='Use installed certificate-verifying Windows Schannel client')
    a = ap.parse_args(); catalog = Path(a.raw_gis_catalog)
    if not math.isfinite(a.raw_pause_seconds) or not 0 <= a.raw_pause_seconds <= 120:
        raise ValueError('Invalid raw request pause')
    cfg = json.loads(catalog.read_text(encoding='utf-8')); out = Path(a.out)
    if out.exists() or cfg['purpose'] != 'raw-gis-discovery':
        raise ValueError('Fresh raw discovery output required')
    items = cfg['assets']; limit = int(cfg['max_download_bytes']); per = int(cfg['max_asset_bytes'])
    if not 1 <= len(items) <= 40 or not 0 < per <= limit <= 700*2**20:
        raise ValueError('Bounded acquisition required')
    ids = [v['id'] for v in items]
    if len(ids) != len(set(ids)) or any(not s.replace('_','').isalnum() for s in ids):
        raise ValueError('Invalid identities')
    if any(urlparse(row['url']).scheme != 'https' for row in items):
        raise ValueError('HTTPS required')
    if not 40 <= a.budget_seconds <= 1800: raise ValueError('Invalid time budget')
    if bool(a.recover_raw_archive) != bool(a.recover_sha256):
        raise ValueError('Recovery requires exact source hash')
    source = Path(a.recover_raw_archive) if a.recover_raw_archive else None
    if source and hashlib.file_digest(source.open('rb'), 'sha256').hexdigest() != a.recover_sha256:
        raise ValueError('Recovery source identity changed')
    out.mkdir(); archive = out/'raw_gis_assets.zip'; total = 0; complete = set()
    deadline = time.monotonic() + a.budget_seconds
    report = dict(schema='raw-gis-discovery-v2', qualified_bank=False, assets=[], download_complete=False,
                  catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
                  producer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  recovery_source=str(source) if source else None, recovery_sha256=a.recover_sha256)
    rows = {v['id']+'.raw': v for v in items}
    have_download = False
    if a.raw_pause_seconds: report['request_pause_seconds'] = a.raw_pause_seconds
    def http_evidence(response):
        headers = response.headers or {}
        names = ('Date', 'Content-Type', 'Retry-After', 'RateLimit-Limit',
                 'RateLimit-Remaining', 'RateLimit-Reset', 'X-RateLimit-Limit',
                 'X-RateLimit-Remaining', 'X-RateLimit-Reset')
        return dict(http_status=response.code,
                    response_headers={k:headers.get(k) for k in names if headers.get(k) is not None})

    def retain(name, raw, origin, **metadata):
        nonlocal total
        if not raw or len(raw) > per or total + len(raw) > limit:
            raise ValueError('Response exceeded declared bound')
        with zipfile.ZipFile(archive, 'a' if archive.exists() else 'x', compression=zipfile.ZIP_STORED) as bundle:
            bundle.writestr(name, raw)
        with archive.open('r+b') as stream: stream.flush(); os.fsync(stream.fileno())
        total += len(raw); complete.add(name)
        report['assets'].append(dict(rows[name], member=name, bytes=len(raw), origin=origin,
                                    sha256=hashlib.sha256(raw).hexdigest(), **metadata))
        print(origin, name, len(raw), flush=True)

    try:
        if source:
            with source.open('rb') as stream:
                for name, raw, offset in stored_records(stream, rows, per):
                    retain(name, raw, 'recovered_crc_verified', source_local_header_offset=offset)
        for name, row in rows.items():
            if name in complete: continue
            pause = a.raw_pause_seconds if have_download else 0
            if time.monotonic() + pause + 36 >= deadline: raise TimeoutError('Cooperative acquisition budget reached')
            if pause:
                time.sleep(pause)
                if time.monotonic() + 36 >= deadline: raise TimeoutError('Cooperative acquisition budget reached after pause')
            started = time.monotonic(); chunks = []; count = 0
            response_context = (verified_windows_response(row['url'], per, out/(row['id']+'_https'))
                                if a.raw_windows_https else urllib.request.urlopen(row['url'], timeout=30))
            with response_context as response:
                metadata = dict(response_url=response.url, content_type=response.headers.get('Content-Type'))
                if a.raw_response_evidence: metadata.update(http_evidence(response))
                while True:
                    if time.monotonic() + 31 >= deadline: raise TimeoutError('Cooperative response budget reached')
                    chunk = response.read(min(256*1024, per-count+1))
                    if not chunk: break
                    chunks.append(chunk); count += len(chunk)
                    if count > per or total + count > limit: raise ValueError('Response exceeded declared bound')
            retain(name, b''.join(chunks), 'downloaded', seconds=time.monotonic()-started, **metadata)
            have_download = True
        with zipfile.ZipFile(archive) as bundle:
            if set(bundle.namelist()) != set(rows) or bundle.testzip() is not None:
                raise ValueError('Final archive readback failed')
        report['download_complete'] = True
    except BaseException as exc:
        report['failure'] = dict(type=type(exc).__name__, message=str(exc))
        if a.raw_response_evidence and isinstance(exc, urllib.error.HTTPError):
            report['failure'].update(http_evidence(exc))
            exc.close()
        raise
    finally:
        report.update(download_bytes=total, missing_members=sorted(set(rows)-complete))
        if archive.exists():
            with archive.open('rb') as stream: report['archive_sha256'] = hashlib.file_digest(stream,'sha256').hexdigest()
        with (out/'manifest.json').open('x', encoding='utf-8') as stream:
            json.dump(report,stream,indent=2); stream.flush(); os.fsync(stream.fileno())

if __name__ == "__main__":
    import sys
    if "--raw-gis-catalog" in sys.argv: acquire_raw_gis()
    elif "--imagery-catalog" in sys.argv: acquire_scientific_imagery()
    elif "--fine-gis-catalog" in sys.argv: acquire_fine_gis_catalog()
    elif "--reference-catalog" in sys.argv: acquire_reference_catalog()
    else: raise SystemExit("Fine-GIS catalogue required; no ETOPO default or fidelity expectation")
