"""Extract native Union River BAG refinements intersecting the pilot survey window."""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import traceback
import xml.etree.ElementTree as ET

def record_startup_failure(kind, val, tb):
    dest = Path(sys.argv[sys.argv.index('--out') + 1])
    dest.mkdir(exist_ok=True)
    (dest / 'FAILURE.txt').write_text(''.join(traceback.format_exception(kind, val, tb)), encoding='utf8')


sys.excepthook = record_startup_failure
import numpy as np

ROUND = Path(__file__).resolve().parent
URL = 'https://data.ngdc.noaa.gov/platforms/ocean/nos/coast/H14001-H16000/H14187/BAG/H14187_MB_VR_MLLW_1of1.bag'
SIZE = 1023051571
MODIFIED = 'Fri, 29 May 2026 20:31:43 GMT'
# Padded retrieval envelope in the common zone 19 chart, checked at measurement.
BOX = (535180, 4905650, 535470, 4905935)


def save(p, value):
    p.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf8')


class BagRanges(io.RawIOBase):
    block = 262144

    def __init__(self, out):
        self.out = out
        self.pos = 0
        self.cache = {}
        self.receipt = out / 'TRANSFER.json'
        self.requests = []
        ctl = json.loads((ROUND / 'CONTROL.json').read_text(encoding='utf-8-sig'))
        used = sum(sum(v['reserved'] for v in json.loads(p.read_text())['ranges'])
                   for p in ROUND.glob('acquire_r*/out/TRANSFER.json'))
        self.limit = ctl['transfer_bytes'] - used
        self.reserved = 0

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, SIZE)[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def fetch(self, index):
        start = index * self.block
        length = min(SIZE - start, self.block)
        assert length > 0 and self.reserved + length <= self.limit, 'Transfer ceiling'
        self.reserved += length
        row = dict(start=start, reserved=length)
        self.requests.append(row)
        self.persist()
        headers = self.out / 'last_headers.txt'
        proc = subprocess.run(['C:/Windows/System32/curl.exe','--silent','--show-error','--fail',
            '--proto','=https','--connect-timeout','5','--max-time','10','--max-filesize',str(length),
            '--header','If-Unmodified-Since: '+MODIFIED,'--range',f'{start}-{start+length-1}',
            '--dump-header',str(headers),URL], capture_output=True)
        if proc.returncode:
            raise IOError(proc.stderr.decode(errors='replace'))
        hdr = headers.read_text().lower()
        assert re.search(r'http/\S+ 206\b', hdr) and f'content-range: bytes {start}-{start+length-1}/{SIZE}' in hdr
        assert 'last-modified: '+MODIFIED.lower() in hdr and len(proc.stdout)==length
        row.update(received=length, sha256=hashlib.sha256(proc.stdout).hexdigest())
        self.persist()
        self.cache[index] = proc.stdout

    def persist(self):
        save(self.receipt, dict(url=URL, object_length=SIZE, last_modified=MODIFIED, ranges=self.requests))

    def readinto(self, buf):
        size = min(len(buf), SIZE-self.pos)
        off = 0
        while off < size:
            ix, within = divmod(self.pos, self.block)
            if ix not in self.cache:
                self.fetch(ix)
            part = self.cache[ix][within:within+size-off]
            memoryview(buf)[off:off+len(part)] = part
            off += len(part)
            self.pos += len(part)
        return size


from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread


@contextmanager
def bag_path(out):
    with BagRanges(out) as stream:
        class Endpoint(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                pass

            def do_HEAD(self):
                if self.path != '/H14187.bag':
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header('Content-Length', str(SIZE))
                self.send_header('Accept-Ranges', 'bytes')
                self.end_headers()

            def do_GET(self):
                if self.path != '/H14187.bag':
                    self.send_error(404)
                    return
                match = re.fullmatch(r'bytes=(\d+)-(\d+)', self.headers.get('Range', ''))
                if not match:
                    self.send_error(416)
                    return
                start,end=map(int,match.groups())
                end=min(end,SIZE-1)
                if not 0<=start<=end or end-start+1>32000000:
                    self.send_error(416)
                    return
                try:
                    stream.seek(start)
                    data=bytearray(end-start+1)
                    assert stream.readinto(data)==len(data)
                except Exception:
                    (out/'RANGE_ERROR.txt').write_text(traceback.format_exc(),encoding='utf8')
                    self.send_error(503)
                    return
                self.send_response(206)
                self.send_header('Content-Length',str(len(data)))
                self.send_header('Content-Range',f'bytes {start}-{end}/{SIZE}')
                self.end_headers()
                self.wfile.write(data)

        with HTTPServer(('127.0.0.1',0),Endpoint) as server:
            thread=Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                yield f'/vsicurl/http://127.0.0.1:{server.server_port}/H14187.bag'
            finally:
                server.shutdown()
                thread.join()


def extract(out):
    with bag_path(out) as path:
        cmd=[sys.executable,'-B',__file__,'--decode',path,str(out)]
        p=subprocess.run(cmd,capture_output=True)
        if p.returncode:
            raise RuntimeError(p.stderr.decode(errors='replace'))


def decode(path,out):
    import rasterio
    with rasterio.Env(GDAL_PAM_ENABLED='NO', GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',
                      GDAL_HTTP_MULTIRANGE='SERIAL', GDAL_HTTP_TIMEOUT='6', GDAL_HTTP_MAX_RETRY='0') as env:
        assert 'BAG' in env.drivers(), 'Project GIS runtime lacks GDAL BAG'
        with rasterio.open(path, driver='BAG', MODE='LOW_RES_GRID') as base:
            save(out/'BASE.json',dict(shape=base.shape, bounds=list(base.bounds), crs=base.crs.to_wkt(),
                                     spacing=base.res, metadata=base.tags()))
            save(out/'PRODUCT_METADATA.json',base.tags(ns='xml:BAG'))
        opts=dict(MINX=str(BOX[0]),MINY=str(BOX[1]),MAXX=str(BOX[2]),MAXY=str(BOX[3]),
                  RESX='1',RESY='1',MODE='RESAMPLED_GRID',VALUE_POPULATION='MAX')
        with rasterio.open(path, driver='BAG', **opts) as src:
            data=src.read(masked=True).filled(np.nan)
            assert src.count==2 and data.shape[1:]==(BOX[3]-BOX[1],BOX[2]-BOX[0])
            np.savez_compressed(out/'nodes.npz',elevation=data[0],uncertainty=data[1])
            save(out/'WINDOW.json',dict(box=BOX, shape=src.shape, transform=list(src.transform)[:6],
                crs=src.crs.to_wkt(), bands=src.descriptions, node_bins=int(np.isfinite(data[0]).sum()),
                options=opts, method='Maximum native node in each 1 m bin. Empty bins remain missing.'))


if __name__ == '__main__':
    if sys.argv[1]=='--decode':
        sys.excepthook=sys.__excepthook__
        decode(sys.argv[2],Path(sys.argv[3]))
        sys.exit(0)
    parser=argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    dest=parser.parse_args().out
    dest.mkdir(exist_ok=True)
    try:
        extract(dest)
    except BaseException:
        (dest/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
