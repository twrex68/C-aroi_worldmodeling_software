"""Native Stage C component context, streamed across LP without crop relabelling.

Component IDs follow scipy.ndimage.label's first-cell order. Only compact
global statistics and requested window labels survive the row scan. This is
source context, not a replacement for the remaining Stage C equations.
"""
from contextlib import ExitStack
from pathlib import Path
import zipfile
import numpy as np
from scipy import ndimage as ndi
from inventory_carrand_v4 import npy_header


class Members:
    def __init__(self, specifications):
        self.stack = ExitStack()
        self.streams = {}
        self.shape = None
        for key, (path, member) in specifications.items():
            archive = self.stack.enter_context(zipfile.ZipFile(path))
            stream = self.stack.enter_context(archive.open(member + '.npy'))
            shape, dtype = npy_header(stream, np)
            if len(shape) != 2 or (self.shape is not None and shape != self.shape):
                raise ValueError('Mismatched primitive native rasters')
            self.shape = shape
            self.streams[key] = stream, dtype

    def rows(self, count):
        out = {}
        for key, (stream, dtype) in self.streams.items():
            raw = stream.read(count * self.shape[1] * dtype.itemsize)
            if len(raw) != count * self.shape[1] * dtype.itemsize:
                raise ValueError('Truncated source member')
            out[key] = np.frombuffer(raw, dtype).reshape(count, self.shape[1])
        return out

    def close(self):
        try:
            for stream, _ in self.streams.values():
                if stream.read(1):
                    raise ValueError('Unexpected trailing member bytes')
        finally:
            self.stack.close()


class Components:
    """8-neighbour strip labelling with an exact three-neighbour seam union."""
    def __init__(self, width, boxes):
        self.width = width
        self.boxes = boxes
        self.windows = [np.zeros((b[1]-b[0], b[3]-b[2]), np.int32) for b in boxes]
        self.parent = [0]
        self.parts = [None]
        self.last = np.zeros(width, np.int32)

    def root(self, a):
        while self.parent[a] != a:
            self.parent[a] = self.parent[self.parent[a]]
            a = self.parent[a]
        return a

    def add(self, mask, y0, z13, reference):
        lab, n = ndi.label(mask, np.ones((3, 3), bool))
        off = len(self.parent) - 1
        objects = ndi.find_objects(lab)
        ids = np.arange(1, n+1)
        sizes = np.bincount(lab.ravel(), minlength=n+1)
        lo = ndi.minimum(z13, lab, ids)
        hi = ndi.maximum(z13, lab, ids)
        top = ndi.maximum(reference, lab, ids)
        for j, sl in enumerate(objects, 1):
            m = lab[sl] == j
            rc = m.sum(1, dtype=np.int64)
            cc = m.sum(0, dtype=np.int64)
            sy = int(rc @ np.arange(y0+sl[0].start, y0+sl[0].stop, dtype=np.int64))
            sx = int(cc @ np.arange(sl[1].start, sl[1].stop, dtype=np.int64))
            first = (y0+sl[0].start)*self.width + sl[1].start + int(np.flatnonzero(m[0])[0])
            self.parent.append(off+j)
            self.parts.append(dict(first=first, px=int(sizes[j]), sum_y=sy, sum_x=sx,
                bbox=[y0+sl[0].start, y0+sl[0].stop, sl[1].start, sl[1].stop],
                z13_min=float(lo[j-1]), z13_max=float(hi[j-1]), reference_max=float(top[j-1])))
        lab[lab > 0] += off
        pairs = []
        for a, b in ((self.last, lab[0]), (self.last[:-1], lab[0, 1:]), (self.last[1:], lab[0, :-1])):
            valid = (a > 0) & (b > 0)
            pairs.extend(np.unique(np.stack((a[valid], b[valid]), axis=1), axis=0).tolist())
        for a, b in pairs:
            ra, rb = self.root(a), self.root(b)
            if ra != rb:
                self.parent[max(ra, rb)] = min(ra, rb)
        for b, out in zip(self.boxes, self.windows):
            ya, yb = max(y0, b[0]), min(y0+len(mask), b[1])
            if ya < yb:
                out[ya-b[0]:yb-b[0]] = lab[ya-y0:yb-y0, b[2]:b[3]]
        self.last = lab[-1].copy()

    def finish(self, region):
        merged = {}
        roots = np.zeros(len(self.parent), np.int32)
        for j in range(1, len(self.parent)):
            r = self.root(j)
            roots[j] = r
            a = self.parts[j]
            if r not in merged:
                merged[r] = dict(a, bbox=list(a['bbox']))
                continue
            b = merged[r]
            for key in ('px', 'sum_y', 'sum_x'):
                b[key] += a[key]
            for key in ('first', 'z13_min'):
                b[key] = min(b[key], a[key])
            for key in ('z13_max', 'reference_max'):
                b[key] = max(b[key], a[key])
            b['bbox'] = [min(b['bbox'][0], a['bbox'][0]), max(b['bbox'][1], a['bbox'][1]),
                         min(b['bbox'][2], a['bbox'][2]), max(b['bbox'][3], a['bbox'][3])]
        ordered = sorted(merged, key=lambda r: merged[r]['first'])
        remap = np.zeros(len(self.parent), np.int32)
        records = []
        for label, r in enumerate(ordered, 1):
            remap[r] = label
            a = merged[r]
            a['label'] = label
            a['centroid_yx'] = [a['sum_y']/a['px'], a['sum_x']/a['px']]
            if overlaps(a['bbox'], region):
                records.append(a)
        labels = remap[roots]
        return dict(n_components=len(ordered), pixels=sum(v['px'] for v in merged.values()),
                    records=records), [labels[w] for w in self.windows]


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def scan(partition, z13_path, reference_path, boxes, region, block_rows=64):
    source = Members({'cls': (partition, 'cls'), 'lake_id': (partition, 'lake_id')})
    h, w = source.shape
    z13 = np.load(z13_path, mmap_mode='r', allow_pickle=False)
    ref = np.load(reference_path, mmap_mode='r', allow_pickle=False)
    if z13.shape != (h, w) or ref.shape != (h, w):
        raise ValueError('Reference shape mismatch')
    names = ('range_stamp', 'lone_stamp', 'hill_stamp', 'inventory_land', 'legacy_land')
    builders = {key: Components(w, boxes) for key in names}
    raw = [{key: np.empty((b[1]-b[0], b[3]-b[2]), dtype) for key, dtype in
            (('cls', np.uint8), ('lake_id', np.int32), ('z13', np.float32), ('reference', np.float32))} for b in boxes]
    for y0 in range(0, h, block_rows):
        count = min(block_rows, h-y0)
        values = source.rows(count)
        cls, lid = values['cls'], values['lake_id']
        zz, rr = z13[y0:y0+count], ref[y0:y0+count]
        masks = (cls == 4, cls == 5, cls == 6, ~np.isin(cls, (0,1,2,3)) & (lid == 0),
                 ~np.isin(cls, (0,1,2)) & (lid == 0))
        for key, mask in zip(names, masks):
            builders[key].add(mask, y0, zz, rr)
        for b, arrays in zip(boxes, raw):
            ya, yb = max(y0, b[0]), min(y0+count, b[1])
            if ya < yb:
                for key, array in (('cls', cls), ('lake_id', lid), ('z13', zz), ('reference', rr)):
                    arrays[key][ya-b[0]:yb-b[0]] = array[ya-y0:yb-y0, b[2]:b[3]]
    source.close()
    result = {}
    for key, builder in builders.items():
        summary, labels = builder.finish(region)
        result[key] = summary
        for arrays, lab in zip(raw, labels):
            arrays[key+'_label'] = lab
    return dict(native_shape=[h,w], block_rows=block_rows, components=result), raw
