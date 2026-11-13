"""Extend the existing feasible initializer with an explicit physical metric.

REUSE CHECK: v138 geometry/distances, noise v1 Gaussian lattice and existing
dissection remain the owners. Default arithmetic and generation size stay fixed.
"""
from pathlib import Path


def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_plains_stage_v138.py').read_text(encoding='utf-8')
    start=old.index('def carve_reference_district_feasible(')
    stop=old.index('\ndef local_receiving_perturbation(',start)
    body=old[start:stop]
    def change(a,b):
        nonlocal body
        assert body.count(a)==1,a
        body=body.replace(a,b)
    change('taper_m=1000., enabled=False):','taper_m=1000., enabled=False, metric_frame=None):')
    change('    if not np.isfinite(spacing_m)',"    metric_geometry = metric = None\n    if metric_frame is not None:\n        metric_geometry, metric = district_latlon_geometry(metric_frame, base.shape)\n    if metric is None and (not np.isfinite(spacing_m)")
    change('not (1000./spacing_m).is_integer():','not (1000./spacing_m).is_integer()):')
    change('    if type(seed) is not int',"    if metric is not None:\n        spacing_m=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.\n    if type(seed) is not int")
    a=body.index('    steps = int(1000 / spacing_m)');b=body.index('    requested_amplitude=amplitude',a)
    legacy=body[a:b]
    body=body[:a]+'''    if metric is None:
'''+''.join('    '+line+'\n' for line in legacy.splitlines())+'''    else:
        noise, noise_geometry = district_metric_noise(metric_frame, seed, targets['structure_hurst'])
        relief, centres = district_metric_relief(noise, free, metric_frame)
        if len(relief)<3 or np.median(relief)<=0:
            raise ValueError('Insufficient complete physical 1 km initialization support')
        amplitude=targets['relief_1km_mw_m']/float(np.median(relief))
        taper=smoothstep(np.clip(district_control_distance(authored,context,metric_frame)/taper_m,0,1))
'''+body[b:]
    change("    geom = {k:np.full(base.shape,v) for k,v in dict(gyy=s,gxy=0.,gyx=0.,gxx=s,area_km2=s*s).items()}","    geom = ({k:np.full(base.shape,v) for k,v in dict(gyy=s,gxy=0.,gyx=0.,gxx=s,area_km2=s*s).items()} if metric is None else metric)")
    a=body.index('        width_px = ');b=body.index('        # Limit cumulative',a)
    legacy=body[a:b]
    body=body[:a]+'''        if metric is None:
'''+''.join('    '+line+'\n' for line in legacy.splitlines())+'''        else:
            width_m=np.maximum(spacing_m,depth/np.tan(np.radians(targets['slope_p50_deg'])))
            carved,channel,max_cut=dissect_metric(carved,carved,area,receiver,depth,width_m,
                np.zeros(base.shape),threshold,1.,1.,fixed,np.zeros(base.shape,bool),1.,
                geometry=metric_geometry,minimum_width_m=spacing_m)
'''+body[b:]
    change('    return result,stages,report',"    if metric is not None:\n        report.update(metric_kind='registered_latlon',metric_frame=metric_frame,noise_geometry=noise_geometry,\n            relief_window='1000 m meridian by centre-parallel angular box; bilinear clipped boundaries',\n            complete_relief_centres=len(relief),channel_width_units='metres',\n            conditioning_volume_m3=float(np.sum(correction*metric['area_km2'])*1e6))\n    return result,stages,report")
    addition=(Path(__file__).with_name('plains_metric_initialization_v139.inc')).read_text(encoding='utf-8')
    target=root/'l3_plains_stage_v139.py';assert not target.exists()
    target.write_bytes((old[:start]+body+old[stop:]+addition).encode('utf-8'))


if __name__=='__main__':main()
