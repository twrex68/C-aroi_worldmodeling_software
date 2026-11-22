"""Retain one official Riegl raster and locator metadata with verifiable identities."""
import argparse
import hashlib
import json
import ssl
import urllib.request
from pathlib import Path

import certifi

ROUND = Path(__file__).resolve().parent
HOST = 'https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/'
DEM = HOST + 'dem/ME_Blue_Hill_Bay_RIEGL_DEM_2017_8527/'
LAND = ROUND.parent / 'LP_R04_20261025/district_us_cog_20261110/out/blue_hill_bay.tif'


def outdir():
    parser = argparse.ArgumentParser()
    for name in ('root', 'work', 'out'):
        parser.add_argument('--' + name, required=True, type=Path)
    return parser.parse_args().out


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def fetch(url, path, limit):
    context = ssl.create_default_context(cadata=Path(certifi.where()).read_text('ascii'))
    with urllib.request.urlopen(url, timeout=12, context=context) as response:
        length = response.headers.get('Content-Length')
        if length and int(length) > limit:
            raise ValueError(f'{url} exceeds {limit} bytes')
        count = 0
        digest = hashlib.sha256()
        with path.open('xb') as target:
            while chunk := response.read(262144):
                count += len(chunk)
                if count > limit:
                    raise ValueError('Download cap')
                digest.update(chunk)
                target.write(chunk)
        if length and int(length) != count:
            raise ValueError('Short response')
        return dict(url=response.url, name=path.name, bytes=count, sha256=digest.hexdigest())


if __name__ == '__main__':
    out = outdir()
    downloads = []
    for url, name, limit in [
        (DEM + 'me2017_blue_hill_bay_riegl_dem_m8527_met.xml', 'dem.xml', 300000),
        (DEM + 'rielg_dtm.tif', 'rielg_dtm.tif', 64000000),
        (HOST + '?list-type=2&prefix=laz/geoid18/8525/&max-keys=500', 'tiles.xml', 300000),
        (HOST + '?list-type=2&prefix=laz/geoid12b/8525/&max-keys=500', 'tiles12.xml', 300000),
    ]:
        downloads.append(fetch(url, out / name, limit))
        save(out / 'RECEIPTS.json', downloads)
