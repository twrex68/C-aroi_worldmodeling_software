"""Registered regional datum queries with the complete authored raise mask.

Query boundaries do not truncate either finite 32-cell transition. The coarse
datum keeps its existing nearest-edge interpolation convention. This supplies
datum controls only; land eligibility, shore floors and Saral priority follow.
"""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, file_identity
from adopt_saral_feature_cuts_v2 import read, arrays


def registered(array, origin, box, fill=0):
    out = np.full((box[1]-box[0], box[3]-box[2]), fill, array.dtype)
    y0, y1 = max(box[0], origin[0]), min(box[1], origin[0]+array.shape[0])
    x0, x1 = max(box[2], origin[1]), min(box[3], origin[1]+array.shape[1])
    if y0 < y1 and x0 < x1:
        out[y0-box[0]:y1-box[0], x0-box[2]:x1-box[2]] = array[y0-origin[0]:y1-origin[0], x0-origin[1]:x1-origin[1]]
    return out


class RegionalDatum:
    def __init__(self, binding):
        self.binding = binding
        for key, ref in binding['inputs'].items():
            assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
        refs = binding['inputs']; registration = read(refs['registration'])
        self.mask_box = registration['raise_mask_bbox_y0_y1_x0_x1']
        self.mask_origin = (self.mask_box[0], self.mask_box[2])
        self.mask = np.load(ROOT/refs['raise_mask']['path'], mmap_mode='r', allow_pickle=False)
        assert self.mask.shape == (self.mask_box[1]-self.mask_box[0], self.mask_box[3]-self.mask_box[2])
        assert self.mask.dtype == bool
        with np.load(ROOT/refs['regional_support']['path'], allow_pickle=False) as f:
            self.coarse = f['coarse_plain_datum_m']; self.baseline = f['coarse_reference_base_m']
            self.origin = tuple(map(int, f['native_origin_yx'])); self.shape = tuple(map(int, f['native_shape']))
        cal = read(refs['calibration']); controls = arrays(cal['payload'])
        index = controls['native_plain_index']
        self.cy = index//self.shape[1]+self.origin[0]; self.cx = index%self.shape[1]+self.origin[1]
        self.values = controls['native_plain_datum_m']
        self.step = read(refs['scaffold_control'])['parameters']['coarse_step_native_cells']
        self.radius = binding['radius_native_cells']
        assert self.radius == 32 and cal['bbox'] == [self.origin[0], self.origin[0]+self.shape[0], self.origin[1], self.origin[1]+self.shape[1]]

    def sample(self, array, box):
        yy, xx = np.meshgrid((np.arange(box[0], box[1])-self.origin[0])/self.step,
                             (np.arange(box[2], box[3])-self.origin[1])/self.step, indexing='ij')
        return ndi.map_coordinates(array, [yy, xx], order=1, mode='nearest')

    def blend(self, box):
        r = self.radius+1
        context = [box[0]-r, box[1]+r, box[2]-r, box[3]+r]
        mask = registered(self.mask, self.mask_origin, context)
        if not mask.any():
            return np.zeros((box[1]-box[0], box[3]-box[2]), np.float32)
        dist = ndi.distance_transform_edt(~mask)[r:-r, r:-r]
        t = np.clip(1-dist/self.radius, 0., 1.)
        return (t*t*(3.-2.*t)).astype(np.float32)

    def rectangle(self, box):
        r = self.radius+1
        context = [box[0]-r, box[1]+r, box[2]-r, box[3]+r]
        target = self.sample(self.coarse, context).astype(np.float64)
        use = (self.cy >= context[0]) & (self.cy < context[1]) & (self.cx >= context[2]) & (self.cx < context[3])
        if use.any():
            yy, xx = self.cy[use]-context[0], self.cx[use]-context[2]
            controls = np.zeros(target.shape, bool); controls[yy, xx] = True
            delta = np.zeros(target.shape); delta[yy, xx] = self.values[use]-target[yy, xx]
            distance, near = ndi.distance_transform_edt(~controls, return_indices=True)
            t = np.clip(1-distance/self.radius, 0., 1.); t = t*t*(3.-2.*t)
            target += t*delta[tuple(near)]; target[yy, xx] = self.values[use]
        return dict(target_base_m=target[r:-r, r:-r].astype(np.float32),
                    baseline_base_m=self.sample(self.baseline, box).astype(np.float32), blend_weight=self.blend(box))
