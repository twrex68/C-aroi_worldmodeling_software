"""Bounded native rectangles through original final blend and stamp-base rise.

The query is surrounded by enough original-source context for the two Gaussian
filters and every needed nearest-upland donor. Only real sheet edges reflect.
No local edges become outlets. Current water/datum carry follows this reader.
"""
import numpy as np
from scipy import ndimage as ndi
from carrand_source_prefix_reader_v1 import PrefixReader


class FinalSourceReader:
    def __init__(self, binding, dy, dx):
        self.prefix = PrefixReader(binding); self.shape = self.prefix.shape
        self.dy = dy; self.dx = dx; self.px = (dy+dx)/2.

    def rectangle(self, box, extra_halo=0):
        h, w = self.shape; dy, dx = self.dy, self.dx
        b = [int(v) for v in box]
        assert 0 <= b[0] < b[1] <= h and 0 <= b[2] < b[3] <= w
        smooth_radius = int(4*(5./self.px)+.5)
        blend_radius = int(4*(12./self.px)+.5)
        # A near stamp is <=10 km from an upland source. Any contributing
        # smoothing cell is <=radius pixels away in each axis, so its nearest
        # source is no farther than this triangle-inequality upper bound.
        donor_bound = 10.+np.hypot(smooth_radius*dy, smooth_radius*dx)
        halo = max(blend_radius, smooth_radius+int(np.ceil(donor_bound/min(dy, dx)))+2)+extra_halo
        context = [max(0, b[0]-halo), min(h, b[1]+halo), max(0, b[2]-halo), min(w, b[3]+halo)]
        yy, xx = np.mgrid[context[0]:context[1], context[2]:context[3]]
        index = (yy*w+xx).ravel(); shape = yy.shape
        assert len(index) <= 300000, 'Split query into bounded rectangles'
        out = {k: v.reshape(shape) for k, v in self.prefix.query(index).items()}
        core = (slice(b[0]-context[0], b[1]-context[0]), slice(b[2]-context[2], b[3]-context[2]))
        cls = out['cls']; stamp = np.isin(cls, (4, 5))
        blend = (~out['protect']) & (~np.isin(cls, (4, 5, 6))) & (out['upl_type'] == 0)
        for key in ('acc_crit_km2', 'd_mult', 'k_mult', 'z_start'):
            blurred = ndi.gaussian_filter(out[key].astype(np.float64), 12./self.px)
            out[key] = np.where(blend, blurred, out[key]).astype(out[key].dtype)
        del blurred
        source = (out['upl_type'] != 0) & ~stamp & ~np.isin(cls, (0, 1, 2)) & (out['lake_id'] == 0)
        core_stamp = np.zeros(shape, bool); core_stamp[core] = stamp[core]
        nominal = np.zeros(shape, np.float64); applied = np.zeros(shape, np.float64)
        near = np.zeros(shape, bool); needed = np.zeros(shape, bool); clearance = None
        # Omitted source cells exist only beyond interior context edges. At a
        # true sheet edge, Gaussian reflection is identical to the full source.
        omitted = np.full(shape, np.inf)
        if context[0] > 0: omitted = np.minimum(omitted, (yy-context[0]+1)*dy)
        if context[1] < h: omitted = np.minimum(omitted, (context[1]-yy)*dy)
        if context[2] > 0: omitted = np.minimum(omitted, (xx-context[2]+1)*dx)
        if context[3] < w: omitted = np.minimum(omitted, (context[3]-xx)*dx)
        assert not core_stamp.any() or np.all(omitted[core_stamp] > 10.)
        if source.any() and core_stamp.any():
            distance, (ny, nx) = ndi.distance_transform_edt(~source, sampling=(dy, dx), return_indices=True)
            near = core_stamp & (distance <= 10.)
            needed = ndi.maximum_filter(near, size=2*smooth_radius+1, mode='constant')
            if needed.any():
                clearance = float(np.min(omitted[needed]-distance[needed]))
                assert clearance > 0., 'Nearest-upland context not complete'
            rise = np.zeros(shape, np.float64)
            rise[source] = np.maximum(out['ceiling'][source].astype(np.float64)-out['reference'][source].astype(np.float64), 0.)
            smooth = ndi.gaussian_filter(rise[ny, nx], 5./self.px)
            nominal[near] = np.maximum(smooth[near], 0.)
        if core_stamp.any():
            old = out['ceiling'][core_stamp].astype(np.float64)
            new = np.where(old >= 8424., old, np.minimum(old+nominal[core_stamp], 8424.))
            applied[core_stamp] = new-old
            out['ceiling'][core_stamp] = new
            out['z_start'][core_stamp] = np.minimum(out['z_start'][core_stamp].astype(np.float64)+applied[core_stamp], 8424.)
            lone = core_stamp & (cls == 5); out['lone_target'][lone] = out['ceiling'][lone]
        result = {k: v[core].copy() for k, v in out.items()}
        result['stamp_base_nominal_rise_m'] = nominal[core].astype(np.float32)
        result['stamp_base_applied_rise_m'] = applied[core].astype(np.float32)
        stats = dict(bbox=b, context_bbox=context, halo_native_cells=halo,
            blend_gaussian_radius=blend_radius, stamp_gaussian_radius=smooth_radius,
            theoretical_nearest_donor_bound_km=float(donor_bound), needed_nearest_cells=int(needed.sum()),
            minimum_omitted_donor_clearance_km=clearance, blend_cells=int(blend[core].sum()),
            stamp_cells=int(core_stamp.sum()), near_stamp_cells=int(near.sum()),
            risen_stamp_cells=int((applied[core] > 1e-6).sum()), maximum_stamp_rise_m=float(applied[core].max()),
            source_start_above_ceiling_cells=int((result['z_start'] > result['ceiling']).sum()))
        return result, stats
