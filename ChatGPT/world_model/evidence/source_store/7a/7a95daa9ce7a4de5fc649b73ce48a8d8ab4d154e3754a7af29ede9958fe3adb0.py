"""Bounded equivalents of the original authored-district fjord source geometry."""
import ast
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import carrand_source_noise_v1 as noise_base
import cearoi_native_geom_v1 as geometry
import cearoi_metric_v1 as metric


def metric_rows(transform, erosion_source, shape):
    tree = ast.parse(erosion_source.read_text(encoding='utf-8'))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'geom_from_affine')
    scope = dict(np=np)
    exec(compile(ast.Module([fn], []), str(erosion_source)+'[metric]', 'exec'), scope)
    g = geometry.NativeTransform.from_json(transform); h, w = shape; c0, cy, cx = g.lat_affine(); wh, ww = g.world_shape
    lat = (c0+cy*np.arange(h, dtype=np.float64)+cx*(w/2.))[:, None]
    rows = scope['geom_from_affine'](g.jacobian(), (2*metric.WORLD_LAT_MAX/wh)*metric.KM_PER_DEG, (360./ww)*metric.KM_PER_DEG, lat)
    return (np.hypot(np.asarray(rows['gyy'], np.float64), np.asarray(rows['gxy'], np.float64))[:, 0],
            np.hypot(np.asarray(rows['gyx'], np.float64), np.asarray(rows['gxx'], np.float64))[:, 0])


def district_points(partition, districts, label, rows=64):
    s = context.Members({'cls': (partition, 'cls'), 'lake': (partition, 'lake_id'), 'district': (districts, 'lp')})
    for y in range(0, s.shape[0], rows):
        a = s.rows(min(rows, s.shape[0]-y))
        yy, xx = np.nonzero((a['district'] == label) & ~np.isin(a['cls'], (0, 1, 2)) & (a['lake'] == 0))
        if len(yy):
            yield yy+y, xx
    s.close()


def snapped_axis(iterator, gy, gx, count):
    sums = np.zeros(2); n = 0
    for y, x in iterator():
        sums += [np.sum(y*gy[y]), np.sum(x*gx[y])]; n += len(y)
    if n != count:
        raise ValueError('Incomplete region membership')
    mu = sums/n; cov = np.zeros((2, 2))
    for y, x in iterator():
        yy, xx = y*gy[y]-mu[0], x*gx[y]-mu[1]
        cov[0, 0] += yy@yy; cov[1, 1] += xx@xx; cov[0, 1] += yy@xx
    cov[1, 0] = cov[0, 1]; cov /= n-1
    ev, evec = np.linalg.eigh(cov); principal = evec[:, np.argmax(ev)]
    axis = np.array([0., 1.]) if abs(principal[1]) >= abs(principal[0]) else np.array([-1., 0.])
    projection = np.empty(n, np.float64); cursor = 0
    for y, x in iterator():
        projection[cursor:cursor+len(y)] = (y*gy[y]-mu[0])*axis[0]+(x*gx[y]-mu[1])*axis[1]; cursor += len(y)
    lo, hi = np.percentile(projection, [1, 99], overwrite_input=True); centre = .5*(lo+hi)
    return dict(cells=n, mean_km=mu.tolist(), covariance_km2=cov.tolist(), principal_axis=principal.tolist(),
        axis=axis.tolist(), percentile_1_99_km=[float(lo), float(hi)], centre_km=float(centre), half_length_km=float(max(hi-centre, centre-lo, 1.)))


def coordinate_t(axis, gy, gx, box):
    yy, xx = np.mgrid[box[0]:box[1], box[2]:box[3]]
    p = (yy*gy[yy]-axis['mean_km'][0])*axis['axis'][0]+(xx*gx[yy]-axis['mean_km'][1])*axis['axis'][1]
    return np.clip((p-axis['centre_km'])/axis['half_length_km'], -1., 1.).astype(np.float32)


def density_windows(partition, shape, sigma, boxes, rows=128):
    """Exact finite Gaussian support, including the original sheet edges."""
    source = context.Members({'cls': (partition, 'cls')}); h, w = shape; radius = int(4*sigma+.5)
    buf = np.empty((0, w), bool); origin = 0; consumed = 0; peak = -np.inf
    values = [np.empty((b[1]-b[0], b[3]-b[2]), np.float32) for b in boxes]
    for start in range(0, h, rows):
        end = min(h, start+rows); need = min(h, end+radius)
        if consumed < need:
            more = source.rows(need-consumed)['cls']; buf = np.concatenate((buf, np.isin(more, (5, 6))))
            consumed = need
        full = ndi.gaussian_filter(buf.astype(np.float32), sigma)
        a = full[start-origin:end-origin]; peak = max(peak, float(a.max()))
        for b, out in zip(boxes, values):
            ya, yb = max(start, b[0]), min(end, b[1])
            if ya < yb:
                out[ya-b[0]:yb-b[0]] = a[ya-start:yb-start, b[2]:b[3]]
        keep = max(0, end-radius); buf = buf[keep-origin:].copy(); origin = keep
    source.close()
    return values, peak
