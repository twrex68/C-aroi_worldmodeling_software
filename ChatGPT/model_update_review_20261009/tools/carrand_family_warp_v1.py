"""Stream the original full-sheet Gaussian family warp with its exact RNG order."""
import ast
import hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi


def original(source):
    tree = ast.parse(Path(source).read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_family_warp_field')
    scope = dict(np=np, ndimage=ndi, hashlib=hashlib)
    exec(compile(ast.Module([node], []), str(source), 'exec'), scope)
    return scope['_family_warp_field']


def warp_axis(shape, dy, dx, amplitude, wavelength, slug, axis, boxes, rows=256):
    """One whole-native axis; keep only requested windows and global moments.

    The X stream starts after every padded Y random sample, exactly as in the
    source. Finite Gaussian halos include reflection at the padded global edges.
    Filtering order stays Y then X. Reduction order differs; float32 output is
    checked numerically, never assumed equivalent for every possible input.
    """
    if axis not in ('y', 'x') or rows < 1:
        raise ValueError('Invalid warp axis or strip height')
    h, w = shape
    sigma = max(wavelength/max(dy, dx)/2., 1.)
    radius = int(4.*sigma+.5); pad = int(np.ceil(3.*sigma))+8
    ph, pw = h+2*pad, w+2*pad
    seed = int(hashlib.sha256(('famwarp:'+slug).encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    if axis == 'x':
        for start in range(0, ph, rows):
            discarded = rng.standard_normal((min(rows, ph-start), pw))
        del discarded
    windows = [np.empty((b[1]-b[0], b[3]-b[2]), np.float64) for b in boxes]
    keep = np.empty((0, pw), np.float64); generated = 0; keep_start = 0
    total = 0.; squares = 0.; count = 0
    for start in range(0, ph, rows):
        end = min(ph, start+rows)
        want_start = max(0, start-radius); want_end = min(ph, end+radius)
        extra = rng.standard_normal((want_end-generated, pw))
        kept = keep[want_start-keep_start:]
        raw = np.concatenate((kept, extra), axis=0)
        del extra, kept, keep
        filtered = ndi.gaussian_filter1d(raw, sigma, axis=0)
        ya, yb = max(start, pad), min(end, pad+h)
        if ya < yb:
            f = ndi.gaussian_filter1d(filtered[ya-want_start:yb-want_start], sigma, axis=1)[:, pad:pad+w]
            total += float(f.sum()); squares += float(np.einsum('ij,ij->', f, f)); count += f.size
            for box, target in zip(boxes, windows):
                a, b = max(ya-pad, box[0]), min(yb-pad, box[1])
                if a < b:
                    target[a-box[0]:b-box[0]] = f[a+pad-ya:b+pad-ya, box[2]:box[3]]
            del f
        del filtered
        next_start = max(0, end-radius)
        keep = raw[next_start-want_start:].copy()
        keep_start = next_start; generated = want_end
        del raw
    if count != h*w:
        raise ValueError('Warp global normalization omitted native cells')
    mean = total/count; std = max(float(np.sqrt(squares/count-mean*mean)), 1e-9)
    output = [((a-mean)/std*amplitude).astype(np.float32) for a in windows]
    return output, dict(axis=axis, native_shape=list(shape), full_native_cells=count,
        seed=seed, amplitude_km=amplitude, wavelength_km=wavelength, sigma_px=sigma,
        gaussian_radius_px=radius, random_padding_px=pad, full_padded_shape=[ph, pw],
        first_axis_samples_skipped=ph*pw if axis == 'x' else 0,
        mean=mean, std=std, rows=rows, max_raw_strip_shape=[min(ph, rows+2*radius), pw],
        normalization='Whole-native float64 moments; reduction order may differ from whole-array source')
