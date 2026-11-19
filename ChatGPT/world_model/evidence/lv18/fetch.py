"""lv18 fetch worker: bounded public downloads for the level-plain class screen.

Targets come from CEAROI_LV18_TARGETS (comma separated, keys of WINDOWS.json).
Every HTTP call is logged; failures are retained, never retried automatically
beyond one bounded second attempt inside the same call budget. No credentials,
no account creation, generic client identity, nothing personal in any request.
Retained output per target: GRID.npy (float32 heights), GRID.json (lineage),
raw/ (small text responses). Big intermediate bytes stay in the work directory.
"""
import argparse, hashlib, json, math, os, re, ssl, struct, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

import certifi, shutil, tempfile
# GDAL's schannel curl cannot open a CA file under this project's non-ASCII
# root, and rasterio points GDAL at certifi's bundle on import (fetch_r1 and
# fetch_r2 retained failures). Copy the bundle to an ASCII temp path and pin
# CURL_CA_BUNDLE there BEFORE importing rasterio.
_ca = Path(tempfile.gettempdir()) / 'cearoi_lv18_cacert.pem'
assert all(ord(c) < 128 for c in str(_ca)), 'ASCII CA path required'
shutil.copyfile(certifi.where(), _ca)
os.environ['CURL_CA_BUNDLE'] = str(_ca)
os.environ['GDAL_CURL_CA_BUNDLE'] = str(_ca)  # the wheel otherwise injects the non-ASCII venv path here
os.environ.setdefault('GDAL_HTTP_MAX_RETRY', '2')
os.environ.setdefault('GDAL_HTTP_RETRY_DELAY', '2')
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
os.environ.setdefault('VSI_CACHE', 'TRUE')
os.environ.setdefault('VSI_CACHE_SIZE', '100000000')
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from rasterio.warp import transform_bounds

UA = 'cearoi-worldmodel-research/1.0'
CTX = ssl.create_default_context(cafile=certifi.where())
CALLS = []

def utc():
    return datetime.now(timezone.utc).isoformat()

def http(url, binary=False, timeout=90, max_bytes=350_000_000, method='GET', rng=None):
    rec = dict(url=url, method=method, range=rng, utc=utc())
    t0 = time.monotonic()
    try:
        headers = {'User-Agent': UA}
        if rng:
            headers['Range'] = 'bytes=%d-%d' % rng
        req = urllib.request.Request(url, method=method, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            if method == 'HEAD':
                body = b''
            else:
                body = r.read(max_bytes + 1)
                if len(body) > max_bytes:
                    raise RuntimeError('Response exceeds bounded size %d' % max_bytes)
            rec.update(status=r.status, bytes=len(body),
                       content_length=r.headers.get('Content-Length'),
                       content_type=r.headers.get('Content-Type'),
                       accept_ranges=r.headers.get('Accept-Ranges'),
                       seconds=round(time.monotonic() - t0, 3))
            CALLS.append(rec)
            return r.status, dict(r.headers), body
    except Exception as e:
        rec.update(error=repr(e)[:500], seconds=round(time.monotonic() - t0, 3))
        CALLS.append(rec)
        return None, {}, repr(e).encode()

def keep_raw(tdir, name, body):
    raw = tdir / 'raw'; raw.mkdir(parents=True, exist_ok=True)
    (raw / name).write_bytes(body[:2_000_000])

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def retain(tdir, target, spec, arr, crs, transform, urls, note=''):
    arr = np.asarray(arr, dtype=np.float32)
    tdir.mkdir(parents=True, exist_ok=True)
    npy = tdir / 'GRID.npy'
    np.save(npy, arr)
    finite = np.isfinite(arr)
    meta = dict(target=target, title=spec['title'], bbox=spec['bbox'],
                provider=spec['provider'], licence=spec['licence'],
                native=spec['native'], datum=spec['datum'], note=note,
                crs=str(crs), transform=list(transform)[:6], shape=list(arr.shape),
                source_urls=urls, fetched_utc=utc(),
                npy_sha256=hashlib.sha256(npy.read_bytes()).hexdigest(),
                finite_cells=int(finite.sum()), total_cells=int(arr.size),
                height_min=float(np.nanmin(np.where(finite, arr, np.nan))) if finite.any() else None,
                height_max=float(np.nanmax(np.where(finite, arr, np.nan))) if finite.any() else None)
    (tdir / 'GRID.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    return meta

def gdal_env():
    # Override the CA bundle GDAL was pointed at during import (non-ASCII venv
    # path, unreadable by schannel) with the ASCII temp copy.
    return rasterio.Env(CURL_CA_BUNDLE=os.environ['CURL_CA_BUNDLE'],
                        GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')

def read_window(url, bbox, decimate_to_m=None):
    with gdal_env(), rasterio.open(url) as src:
        rb = transform_bounds('EPSG:4326', src.crs, *bbox, densify_pts=21)
        win = from_bounds(*rb, transform=src.transform).round_offsets().round_lengths()
        win = win.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
        if win.width <= 0 or win.height <= 0:
            raise RuntimeError('Window empty on source grid')
        out_shape = None
        if decimate_to_m:
            native = abs(src.transform.a)
            if src.crs.is_geographic:
                native = native * 111320.0 * math.cos(math.radians((bbox[1] + bbox[3]) / 2))
            factor = max(1, int(round(decimate_to_m / native)))
            out_shape = (max(1, int(win.height) // factor), max(1, int(win.width) // factor))
        data = src.read(1, window=win, out_shape=out_shape,
                        resampling=Resampling.average if out_shape else Resampling.nearest,
                        masked=True)
        t = src.window_transform(win)
        if out_shape:
            sy = win.height / out_shape[0]; sx = win.width / out_shape[1]
            t = t * t.scale(sx, sy)
        arr = data.filled(np.nan).astype(np.float32)
        if src.nodata is not None:
            arr[arr == src.nodata] = np.nan
        return arr, src.crs, t

def fetch_us(target, spec, tdir):
    bbox = spec['bbox']
    q = ('https://tnmaccess.nationalmap.gov/api/v1/products?datasets='
         + urllib.parse.quote('National Elevation Dataset (NED) 1/3 arc-second')
         + '&bbox=%f,%f,%f,%f&max=20&outputFormat=JSON' % tuple(bbox))
    st, _, body = http(q)
    keep_raw(tdir, 'tnm_products.json', body)
    if st != 200:
        return dict(status='FAILED', stage='tnm_api', detail=body.decode(errors='replace')[:300])
    items = json.loads(body).get('items', [])
    cur = [i for i in items if '/current/' in (i.get('downloadURL') or '')]
    if not cur:
        cur = items
    def contains(i):
        m = re.search(r'n(\d{2})w(\d{3})', i.get('downloadURL') or i.get('title') or '')
        if not m:
            return False
        n, w = int(m.group(1)), int(m.group(2))
        return (n - 1 <= bbox[1] and bbox[3] <= n and -w <= bbox[0] and bbox[2] <= -w + 1)
    cur = [i for i in cur if contains(i)]
    if not cur:
        return dict(status='FAILED', stage='tnm_api', detail='no containing tile among items')
    cur.sort(key=lambda i: i.get('publicationDate') or '', reverse=True)
    url = cur[0]['downloadURL']
    arr, crs, t = read_window(url, bbox)
    meta = retain(tdir, target, spec, arr, crs, t, [q, url])
    return dict(status='RETAINED', cells=meta['total_cells'], source=url)

def fetch_ca(target, spec, tdir):
    bbox = spec['bbox']
    found = None
    for coll in ('hrdem-mosaic-1m', 'hrdem-mosaic-2m'):
        q = ('https://datacube.services.geo.ca/stac/api/search?collections=%s&bbox=%f,%f,%f,%f&limit=5'
             % ((coll,) + tuple(bbox)))
        st, _, body = http(q)
        keep_raw(tdir, 'stac_%s.json' % coll, body)
        if st != 200:
            continue
        for f in json.loads(body).get('features', []):
            for k, a in (f.get('assets') or {}).items():
                if 'dtm' in k.lower() and a.get('href', '').lower().endswith(('.tif', '.tiff')):
                    found = (coll, k, a['href']); break
            if found: break
        if found: break
    if not found:
        return dict(status='FAILED', stage='stac', detail='no dtm asset found in hrdem-mosaic collections')
    arr, crs, t = read_window(found[2], bbox, decimate_to_m=10.0)
    meta = retain(tdir, target, spec, arr, crs, t, [found[2]],
                  note='Decimated averaging read to about 10 m from %s asset %s' % (found[0], found[1]))
    return dict(status='RETAINED', cells=meta['total_cells'], source=found[2])

def fetch_po(target, spec, tdir):
    import zipfile
    from pyproj import Transformer
    bbox = spec['bbox']
    base = 'https://tinitaly.pi.ingv.it/'
    pages = [base + 'download_area_1_1.html', base + 'Download_Area1_1.html', base]
    links, page_used = [], None
    for p in pages:
        st, _, body = http(p, max_bytes=5_000_000)
        if st == 200:
            keep_raw(tdir, 'tinitaly_page_%d.html' % pages.index(p), body)
            links = re.findall(r'href=["\']([^"\']+\.zip)["\']', body.decode(errors='replace'))
            if links:
                page_used = p
                break
    if not links:
        return dict(status='FAILED', stage='tile_index',
                    detail='No direct zip links found on TINITALY pages; retained page bodies.')
    # Tile names look like w50060_s10: row = floor(UTM32 northing km / 10) rounded
    # down to a step of 5 (50 km tiles), column = floor(easting km / 10) likewise.
    tr = Transformer.from_crs('EPSG:4326', 'EPSG:32632', always_xy=True)
    cx, cy = tr.transform((bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2)
    row = int(cy / 10000) // 5 * 5
    col = int(cx / 10000) // 5 * 5
    tried = []
    for r0 in (row, row - 5, row + 5):
        for c0 in (col, col - 5, col + 5):
            name = 'w%03d%02d_s10' % (r0, c0)
            match = [l for l in links if name in l]
            tried.append(name)
            if not match:
                continue
            url = match[0] if match[0].startswith('http') else base + match[0].lstrip('/')
            st, _, body = http(url, max_bytes=320_000_000, timeout=420)
            if st != 200:
                continue
            tmp = Path(os.environ['CEAROI_LV18_WORK']) / (name + '.zip')
            tmp.write_bytes(body)
            with zipfile.ZipFile(tmp) as z:
                tifs = [n for n in z.namelist() if n.lower().endswith(('.tif', '.tiff', '.asc'))]
                if not tifs:
                    return dict(status='FAILED', stage='zip', detail='No raster in ' + name, names=z.namelist()[:10])
                z.extract(tifs[0], tmp.parent)
            arr, crs, t = read_window(str(tmp.parent / tifs[0]), bbox)
            meta = retain(tdir, target, spec, arr, crs, t, [page_used, url],
                          note='TINITALY 1.1 tile %s; window cropped to this tile where it crosses the tile edge.' % name)
            return dict(status='RETAINED', cells=meta['total_cells'], source=url)
    return dict(status='FAILED', stage='tile_match',
                detail='No candidate tile name matched page links.', tried=tried, sample=links[:15])

def fetch_cop30(target, spec, tdir):
    bbox = spec['bbox']
    lon0, lat0 = math.floor(bbox[0]), math.floor(bbox[1])
    assert math.floor(bbox[2] - 1e-9) == lon0 and math.floor(bbox[3] - 1e-9) == lat0, 'bbox must sit in one GLO-30 tile'
    name = 'Copernicus_DSM_COG_10_%s%02d_00_%s%03d_00_DEM' % (
        'N' if lat0 >= 0 else 'S', abs(lat0), 'E' if lon0 >= 0 else 'W', abs(lon0))
    url = 'https://copernicus-dem-30m.s3.amazonaws.com/%s/%s.tif' % (name, name)
    arr, crs, t = read_window(url, bbox)
    meta = retain(tdir, target, spec, arr, crs, t, [url],
                  note='Copernicus GLO-30 DSM tile %s; surface model, vegetation-aware confidence marking required before any use beyond this screen.' % name)
    return dict(status='RETAINED', cells=meta['total_cells'], source=url)

def zip_listing_via_ranges(url, head):
    size = int(head.get('Content-Length', '0') or 0)
    if not size:
        return None, 'no content-length'
    tail = min(1_048_576, size)
    st, _, body = http(url, rng=(size - tail, size - 1), max_bytes=tail + 10)
    if st not in (200, 206):
        return None, 'range read refused (%s)' % st
    i = body.rfind(b'PK\x05\x06')
    if i < 0:
        return None, 'no EOCD in final %d bytes' % tail
    cnt, cd_size, cd_off = struct.unpack('<H', body[i+10:i+12])[0], struct.unpack('<I', body[i+12:i+16])[0], struct.unpack('<I', body[i+16:i+20])[0]
    if cd_off + cd_size > size:
        return None, 'zip64 or inconsistent central directory'
    if size - cd_off <= tail:
        cd = body[len(body) - (size - cd_off):]
    else:
        st2, _, cd = http(url, rng=(cd_off, cd_off + cd_size - 1), max_bytes=cd_size + 10)
        if st2 not in (200, 206):
            return None, 'central directory range refused'
    names, j = [], 0
    while len(names) < 5000:
        j = cd.find(b'PK\x01\x02', j)
        if j < 0:
            break
        nlen = struct.unpack('<H', cd[j+28:j+30])[0]
        names.append(cd[j+46:j+46+nlen].decode(errors='replace'))
        j += 46 + nlen
    return dict(total_bytes=size, entries=cnt, names_sample=names[:400]), None

def fetch_hu(target, spec, tdir):
    url = 'https://inspire.lechnerkozpont.hu/inspire/DEM.zip'
    st, head, body = http(url, method='HEAD', timeout=60)
    if st != 200:
        st, head, body = http(url.replace('https://', 'http://'), method='HEAD', timeout=60)
        if st != 200:
            return dict(status='FAILED', stage='head', detail=body.decode(errors='replace')[:300])
        url = url.replace('https://', 'http://')
    size = int(head.get('Content-Length', '0') or 0)
    listing, err = zip_listing_via_ranges(url, head)
    if listing:
        keep_raw(tdir, 'dem_zip_listing.json', json.dumps(listing, indent=2).encode())
    if size and size <= 150_000_000:
        st, _, body = http(url, max_bytes=160_000_000, timeout=300)
        if st == 200:
            keep_raw(tdir, 'DEM.zip.sha256.txt', (sha_bytes(body) + '  DEM.zip\n').encode())
            return dict(status='METADATA_ONLY', stage='zip',
                        detail='Zip fetched (%d bytes) and listed; grid extraction deferred to qualification.' % len(body),
                        listing=bool(listing))
    return dict(status='METADATA_ONLY' if listing else 'FAILED', stage='zip_listing',
                detail=('Zip is %d bytes; beyond bounded fetch, central directory %s.'
                        % (size, 'listed' if listing else 'not read: ' + str(err))))

def fetch_ar(target, spec, tdir):
    bbox = spec['bbox']
    cap = 'https://wms.ign.gob.ar/geoserver/ows?service=WCS&version=2.0.1&request=GetCapabilities'
    st, _, body = http(cap, max_bytes=20_000_000)
    if st != 200:
        return dict(status='FAILED', stage='wcs_capabilities', detail=body.decode(errors='replace')[:300])
    keep_raw(tdir, 'wcs_capabilities.xml', body)
    ids = re.findall(r'<wcs:CoverageId>([^<]+)</wcs:CoverageId>', body.decode(errors='replace'))
    mde = [i for i in ids if 'mde' in i.lower()]
    if not mde:
        return dict(status='FAILED', stage='wcs_capabilities',
                    detail='No coverage id containing mde among %d ids; first ids retained.' % len(ids),
                    sample=ids[:15])
    cid = sorted(mde)[0]
    g = (cap.replace('GetCapabilities', 'GetCoverage')
         + '&coverageId=' + urllib.parse.quote(cid)
         + '&subset=Long(%f,%f)&subset=Lat(%f,%f)&format=image/geotiff'
         % (bbox[0], bbox[2], bbox[1], bbox[3]))
    st, _, body = http(g, max_bytes=200_000_000, timeout=300)
    if st != 200 or body[:4] not in (b'II*\x00', b'MM\x00*'):
        keep_raw(tdir, 'wcs_getcoverage_error.txt', body[:100_000])
        return dict(status='FAILED', stage='wcs_getcoverage', detail=body[:200].decode(errors='replace'), coverage=cid)
    tmp = tdir.parent.parent / 'w' / (target + '.tif')
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(body)
    with gdal_env(), rasterio.open(tmp) as src:
        arr = src.read(1, masked=True).filled(np.nan).astype(np.float32)
        meta = retain(tdir, target, spec, arr, src.crs, src.transform, [g], note='WCS coverage ' + cid)
    return dict(status='RETAINED', cells=meta['total_cells'], source=cid)

def s3_list(base, prefix, delim='/'):
    u = base + '/?list-type=2&prefix=' + urllib.parse.quote(prefix) + '&max-keys=200' + ('&delimiter=' + delim if delim else '')
    st, _, body = http(u, max_bytes=5_000_000)
    if st != 200:
        return None, None, body
    text = body.decode(errors='replace')
    return re.findall(r'<Key>([^<]+)</Key>', text), re.findall(r'<Prefix>([^<]+)</Prefix>', text), body

def fetch_au(target, spec, tdir):
    bbox = spec['bbox']
    base = 'https://dea-public-data.s3.ap-southeast-2.amazonaws.com'
    for root in ('ga_srtm_dem1sv1_0/', 'dem/', ''):
        keys, prefixes, body = s3_list(base, root)
        if keys is None:
            return dict(status='FAILED', stage='s3_list', detail=body.decode(errors='replace')[:300])
        keep_raw(tdir, 'dea_list_%s.xml' % (root.strip('/').replace('/', '_') or 'root'), body)
        hits = [k for k in (keys or []) if k.lower().endswith(('.tif', '.vrt')) and 'dem' in k.lower()]
        branch = [p for p in (prefixes or []) if 'dem' in p.lower()]
        if hits:
            url = base + '/' + hits[0]
            arr, crs, t = read_window(url, bbox, decimate_to_m=30.0)
            meta = retain(tdir, target, spec, arr, crs, t, [url])
            return dict(status='RETAINED', cells=meta['total_cells'], source=url)
        if branch:
            keys2, prefixes2, body2 = s3_list(base, branch[0])
            keep_raw(tdir, 'dea_list_branch.xml', body2)
            hits2 = [k for k in (keys2 or []) if k.lower().endswith(('.tif', '.vrt'))]
            if hits2:
                url = base + '/' + hits2[0]
                arr, crs, t = read_window(url, bbox, decimate_to_m=30.0)
                meta = retain(tdir, target, spec, arr, crs, t, [url])
                return dict(status='RETAINED', cells=meta['total_cells'], source=url)
    return dict(status='FAILED', stage='s3_list',
                detail='No DEM object found under tried DEA prefixes; listings retained. ELVIS interactive delivery not pursued (no account/email).')

DISPATCH = dict(us_redriver=fetch_us, us_llano=fetch_us, us_delta=fetch_us, us_florida=fetch_us,
                ca_agassiz=fetch_ca, eu_po=fetch_po, eu_alfold=fetch_cop30,
                sa_pampas=fetch_cop30, au_riverine=fetch_cop30)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    os.environ['CEAROI_LV18_WORK'] = a.work
    Path(a.work).mkdir(parents=True, exist_ok=True)
    spec_all = json.loads((Path(a.root) / 'ChatGPT/world_model/evidence/lv18/WINDOWS.json').read_text(encoding='utf-8-sig'))['targets']
    targets = [t for t in os.environ.get('CEAROI_LV18_TARGETS', '').split(',') if t]
    assert targets and all(t in spec_all and t in DISPATCH for t in targets), 'Known targets required'
    results, t0 = {}, time.monotonic()
    for t in targets:
        tdir = out / t
        tdir.mkdir(parents=True, exist_ok=True)
        try:
            results[t] = DISPATCH[t](t, spec_all[t], tdir)
        except Exception as e:
            results[t] = dict(status='FAILED', stage='exception', detail=repr(e)[:500])
        (tdir / 'CALLS.json').write_text(json.dumps([c for c in CALLS], indent=2) + '\n', encoding='utf-8')
    summary = dict(written_utc=utc(), targets=results, elapsed_seconds=round(time.monotonic() - t0, 3),
                   retained=[t for t, r in results.items() if r['status'] == 'RETAINED'])
    (out / 'FETCH.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary))
    return 0

if __name__ == '__main__':
    sys.exit(main())
