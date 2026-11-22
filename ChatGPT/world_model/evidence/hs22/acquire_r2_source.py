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
DLL_HANDLES = [os.add_dll_directory(str(folder)) for folder in
               (Path(sys.executable).parent / 'Library/bin', Path('C:/Program Files/ArcGIS/Pro/bin'))]
import h5py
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
    block = 65536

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


def extract(out):
    with BagRanges(out) as stream, h5py.File(stream, 'r') as bag:
        root = bag['BAG_root']
        xml = root['metadata'][:].tobytes().rstrip(b'\0')
        (out/'bag_metadata.xml').write_bytes(xml)
        tree = ET.fromstring(xml)
        coords = tree.find('.//{*}cornerPoints//{*}coordinates').text.split()
        low,high = [tuple(map(float,s.split(','))) for s in coords]
        meta = root['varres_metadata']
        heights = root['varres_refinements']
        ny,nx = meta.shape
        sx,sy = (high[0]-low[0])/(nx-1),(high[1]-low[1])/(ny-1)
        resolution = [float(v.text) for v in tree.findall('.//{*}axisDimensionProperties//{*}Measure')]
        assert len(resolution)==2 and np.allclose([sx,sy],resolution) and sx==sy
        edge_x,edge_y = low[0]-sx/2,low[1]-sy/2
        c0,r0 = math.floor((BOX[0]-edge_x)/sx),math.floor((BOX[1]-edge_y)/sy)
        c1,r1 = math.floor((BOX[2]-edge_x)/sx),math.floor((BOX[3]-edge_y)/sy)
        assert 0<=c0<=c1<nx and 0<=r0<=r1<ny
        subset = meta[r0:r1+1,c0:c1+1]
        rows = []
        grids = {}
        for iy,ix in np.ndindex(subset.shape):
            v = subset[iy,ix]
            nr,nc = int(v['dimensions_y']),int(v['dimensions_x'])
            if not nr or not nc:
                continue
            i = int(v['index'])
            grid = heights[0,i:i+nr*nc].reshape(nr,nc)
            key = f'r{iy+r0}_c{ix+c0}'
            grids[key] = grid
            rows.append(dict(key=key, index=i, rows=nr, cols=nc,
                sw_node=[edge_x+(ix+c0)*sx+float(v['sw_corner_x']),edge_y+(iy+r0)*sy+float(v['sw_corner_y'])],
                spacing=[float(v['resolution_x']),float(v['resolution_y'])]))
        np.savez_compressed(out/'subgrids.npz', **grids)
        save(out/'WINDOW.json',dict(box=BOX, base_node_sw=low, base_node_ne=high, base_shape=[ny,nx],
            base_spacing=[sx,sy], supercell_rc=[r0,c0,r1,c1],subgrids=rows,
            layers=list(root), native_fields=list(heights.dtype.names), fill=repr(heights.fillvalue)))


if __name__ == '__main__':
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
