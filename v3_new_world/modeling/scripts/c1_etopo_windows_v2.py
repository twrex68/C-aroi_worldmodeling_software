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

if __name__ == "__main__":
    import sys
    if "--reference-catalog" in sys.argv: acquire_reference_catalog()
    else: main()
