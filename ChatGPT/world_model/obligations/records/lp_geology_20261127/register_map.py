"""Register the November 27 legend drawing to the native LP source illustration.

This compares two colour illustrations. It does not access an elevation model,
terrain classification, candidate footprint or generated geology mask.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, signal
from scipy.spatial import cKDTree


REFERENCE = 'Review/Cearoi reference images/Lishan and Palantine V2 flat.png'


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def water(im):
    """The common blue cartographic water ink, including its antialiased edges."""
    grid = np.empty((im.height, im.width), dtype=bool)
    for start in range(0, im.height, 192):
        stop = min(im.height, start + 192)
        patch = np.asarray(im.crop((0, start, im.width, stop)).convert('RGB'), dtype=np.int16)
        red, green, blue = patch.transpose(2, 0, 1)
        grid[start:stop] = (blue - red > 72) & (blue - green > 25)
    return grid


def edge_xy(mask):
    """Half-integer transitions between adjacent source pixel centres."""
    y1, x1 = np.nonzero(mask[:, 1:] != mask[:, :-1])
    y2, x2 = np.nonzero(mask[1:] != mask[:-1])
    return np.column_stack((np.r_[x1 + .5, x2], np.r_[y1, y2 + .5]))


def small_edges(im, size):
    mask = water(im.resize(size, Image.Resampling.NEAREST))
    return mask != ndimage.binary_erosion(mask, border_value=1)


def coarse_start(source, reference):
    sample = 8
    small = (round(source.width/sample), round(source.height/sample))
    edges = small_edges(source, small)
    edges[52:96, :13] = False  # floating palette
    edges[:, :2] = edges[:, -2:] = False
    edges[:2] = edges[-2:] = False
    best = -np.inf
    for scale in np.arange(3., 10.01, .10):
        size = tuple(round(n / (sample * scale)) for n in reference.size)
        ref = small_edges(reference, size)
        proximity = np.exp(-.5 * (ndimage.distance_transform_edt(~ref) / .7) ** 2)
        scores = signal.fftconvolve(proximity, edges[::-1, ::-1], mode='full')
        ij = np.unravel_index(scores.argmax(), scores.shape)
        score = float(scores[ij])
        if score > best:
            offset = np.array(ij[::-1]) - np.array(small) + 1
            ref_step = np.array(reference.size) / size
            scr_step = np.array(source.size) / small
            slope = ref_step / scr_step
            intercept = (offset + .5) * ref_step - slope * (scr_step * .5 - .5) - .5
            best, transform = score, (slope, intercept)
    return transform


def summary(dist):
    return {name: round(float(v), 3) for name, v in zip(
        ('p50', 'p90', 'p95', 'p99'), np.percentile(dist, [50, 90, 95, 99]))}


def register(source_path, ref_path):
    with Image.open(source_path) as source, Image.open(ref_path) as ref:
        assert ref.size == (8192, 7572) and source.size == (1519, 1146)
        slope, intercept = coarse_start(source, ref)
        source_xy, ref_xy = edge_xy(water(source)), edge_xy(water(ref))
    x, y = source_xy.T
    initial_reference_xy = source_xy * slope + intercept
    in_reference = ((initial_reference_xy >= 4 * slope) &
                    (initial_reference_xy < np.array(ref.size) - 4 * slope)).all(axis=1)
    keep = ((x > 4) & (x < 1514) & (y > 4) & (y < 1141) &
            in_reference &
            ~((x < 95) & (y > 420) & (y < 765)) &
            ~((abs(x-1445) < 18) & (abs(y-229) < 18)))
    points = source_xy[keep]
    block = (points // [76, 73]).astype(int)
    held = (block[:, 0] + 3 * block[:, 1]) % 4 == 0
    px, py = points.T
    unmarked = (py > 653) | ((py > 315) & ((px < 498) | (px > 1203)))
    held |= ~unmarked
    train = points[~held]
    tree = cKDTree(ref_xy)
    # Fit independent horizontal and vertical scale and pan. At every iteration
    # distant unmatched features lose weight, e.g. fills obscuring a shoreline.
    for i in range(110):
        predicted = train*slope + intercept
        distances, nearest = tree.query(predicted)
        weights = 1 / (1 + (distances / max(3., 24. * .93**i))**2)
        previous = np.r_[slope, intercept]
        for axis in range(2):
            design = np.column_stack((train[:, axis], np.ones(len(train))))
            slope[axis], intercept[axis] = np.linalg.lstsq(
                design*weights[:, None], ref_xy[nearest, axis]*weights, rcond=None)[0]
        if i > 30 and np.max(abs(previous - np.r_[slope, intercept])) < .001:
            break
    distance, _ = tree.query(points*slope + intercept)
    def validation(subset):
        return dict(edges=int(subset.sum()), native_px=summary(distance[subset]))
    parts = {}
    for name, (x0, y0, x1, y1) in {
        'Wuran and Osul': (730, 190, 955, 320),
        'Carrand': (716, 320, 988, 563),
        'Saral': (550, 369, 630, 438),
        'northern fjords': (210, 18, 1500, 228),
        'southwest coast': (230, 580, 770, 995),
        'southeast coast': (900, 590, 1518, 1142),
    }.items():
        px, py = points.T
        parts[name] = validation(held & (px > x0) & (px < x1) & (py > y0) & (py < y1))
    test = validation(held)
    clean_test = validation(held & unmarked)
    assert len(train) > 3000 and test['edges'] > 1000
    if clean_test['native_px']['p95'] / min(slope) >= 1.:
        raise ValueError(f'Unmarked control shore residual too high: {slope} {intercept} {clean_test}')
    if max(v['native_px']['p90'] for v in parts.values()) / min(slope) >= 2.:
        raise ValueError(f'Regional shoreline mismatch: {slope} {intercept} {parts}')
    margin = int(np.ceil(max(max(d['native_px']['p95'] for d in parts.values()),
                             test['native_px']['p99']) + np.linalg.norm(slope)))
    return {
        'source_sha256': sha(source_path), 'reference': REFERENCE, 'reference_sha256': sha(ref_path),
        'source_size_wh': [1519, 1146], 'native_size_wh': [8192, 7572],
        'screenshot_center_to_native_center_xy': [
            [float(slope[0]), 0., float(intercept[0])], [0., float(slope[1]), float(intercept[1])]],
        'pixel_convention': 'Source and native integer XY coordinates denote pixel centres. Apply the affine matrix to [x,y,1].',
        'method': 'Independent X/Y scale and translation from blue shoreline transitions on the two original map illustrations. Coarse pan/zoom search initialized robust nearest-contour least squares. No terrain raster read.',
        'validation': 'Fit uses unmarked coast in the southern, western and eastern parts of the screenshot with one in four 76-by-73-pixel blocks held out. Screen edges outside the shared field of view and editor controls are excluded. Residuals are distances from withheld screen-water edges to the nearest native water edge. The northern and lake overlays are independently checked against their local shores.',
        'fit_edges': len(train), 'held_out': test, 'held_out_unmarked_control_shore': clean_test, 'held_out_regions': parts,
        'locator_margin_native_px': margin,
        'margin_basis': 'Ceiling of the larger of regional held-out p95 and overall held-out p99, plus one screenshot-pixel diagonal in native units. Screening margin, not a bound on artistic or geological accuracy.',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('screenshot', type=Path)
    parser.add_argument('data_root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    doc = register(args.screenshot, args.data_root / REFERENCE)
    encoded = (json.dumps(doc, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    args.output.write_bytes(encoded)
