"""Retain one official Riegl raster and locator metadata with verifiable identities."""
import argparse
import hashlib
import json
import subprocess
import sys
import traceback
from pathlib import Path

ROUND = Path(__file__).resolve().parent
HOST = 'https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/'
DEM = HOST + 'dem/ME_Blue_Hill_Bay_RIEGL_DEM_2017_8527/'
LAND = ROUND.parent / 'LP_R04_20261025/district_us_cog_20261110/out/blue_hill_bay.tif'


def outdir():
    parser = argparse.ArgumentParser()
    for name in ('root', 'work', 'out'):
        parser.add_argument('--' + name, required=True, type=Path)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    def failure(kind, value, tb):
        (out / 'FAILURE.txt').write_text(''.join(traceback.format_exception(kind, value, tb)), encoding='utf8')
    sys.excepthook = failure
    return out


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def fetch(url, path, limit):
    if path.exists():
        raise FileExistsError(path)
    cmd = ['C:/Windows/System32/curl.exe', '--silent', '--show-error', '--fail',
           '--proto', '=https', '--connect-timeout', '7', '--max-time', '62',
           '--max-filesize', str(limit), '--output', str(path), url]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode:
        raise IOError(result.stderr.decode('utf8', 'replace'))
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return dict(url=url, name=path.name, bytes=path.stat().st_size, sha256=digest)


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
