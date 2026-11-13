"""Physical-grid extension of the existing descriptor framework.
The v3 Earth measurement implementation and its code identities stay unchanged.
"""
import math
import numpy as np
from .district_descriptors import HURST_LAGS_M, _inner, _nanq, _span_mask

def generated_metric_summary(height, mask, frame, *, execution_scope=None):
    """Four conditioning measurements on generated registered spherical terrain.

    Earth references still enter through reference_measures and their existing
    eligibility contract. This opt-in consumer has no source-approval role and
    does not claim the other FrameMeasure descriptors. Complete interpolated
    windows and segments use physical meridian/parallel lengths. Noise-chart
    coordinates are used only for the plane detrend, with distortion reported.
    The bounded component guard stays in place until full working-set evidence.
    """
    import l3_plains_stage_v141 as plains
    h=np.asarray(height);m=np.asarray(mask)
    if (h.ndim!=2 or h.size>plains.district_execution_limits(h.shape,frame,execution_scope)[0] or m.shape!=h.shape or m.dtype!=bool
            or not m.any() or not np.isfinite(h[m]).all()):
        raise ValueError('Bounded finite generated-terrain measurement support required')
    _,metric=plains.district_latlon_geometry(frame,h.shape)
    east,north,chart=plains.district_metric_chart(frame)
    dy=float(np.hypot(metric['gyy'][0,0],metric['gxy'][0,0]))*1000.
    dx=np.hypot(metric['gyx'][:,0],metric['gxx'][:,0])*1000.
    eligible=np.where(m,h,np.nan).astype(float)
    gy,gx=np.gradient(eligible)
    slope=np.degrees(np.arctan(np.hypot(gy/dy,gx/dx[:,None])))
    slope_values=slope[_inner(m)&np.isfinite(slope)]
    relief,centres=plains.district_metric_relief(h,m,frame)
    out=dict(slope_p50_deg=_nanq(slope_values,.5),slope_p90_deg=_nanq(slope_values,.9),
        relief_1km_mw_m=float(np.median(relief)) if len(relief)>=3 else None,
        relief_1km_mw_m_centres=len(relief),structure_hurst=None)
    # Use physical detrend coordinates, then interpolated endpoint values at
    # the declared lag. Full intervening sampled segments must be eligible.
    if m.sum()<3:
        increments={}
    else:
        design=np.column_stack((np.ones(int(m.sum())),east[m],north[m]))
        coef=np.linalg.lstsq(design,h[m],rcond=None)[0]
        hd=np.where(m,h-(coef[0]+coef[1]*east+coef[2]*north),0.)
        increments={}
        for lag in HURST_LAGS_M:
            total=0.;count=0
            for y in range(h.shape[0]):
                length=lag/dx[y];lo=int(math.floor(length));hi=int(math.ceil(length));fraction=length-lo
                if lo<1 or hi>=h.shape[1]:continue
                support=_span_mask(m[y:y+1],hi,1)[0]
                n=h.shape[1]-hi
                delta=(1-fraction)*hd[y,lo:lo+n]+fraction*hd[y,hi:hi+n]-hd[y,:n]
                total+=float(np.sum(delta[support]**2));count+=int(support.sum())
            length=lag/dy;lo=int(math.floor(length));hi=int(math.ceil(length));fraction=length-lo
            if lo>=1 and hi<h.shape[0]:
                support=_span_mask(m,hi,0);n=h.shape[0]-hi
                delta=(1-fraction)*hd[lo:lo+n]+fraction*hd[hi:hi+n]-hd[:n]
                total+=float(np.sum(delta[support]**2));count+=int(support.sum())
            increments[str(lag)]=dict(pairs=count,mean_square_m2=total/count if count else None)
        lags=[lag for lag in HURST_LAGS_M if increments[str(lag)]['pairs']>=100]
        rms=[math.sqrt(increments[str(lag)]['mean_square_m2']) for lag in lags]
        if len(lags)>=4 and all(v>0 for v in rms):
            out['structure_hurst']=float(np.polyfit(np.log(lags),np.log(rms),1)[0])
    out['structure_increments']=increments
    return dict(schema='generated-metric-conditioning-summary-v1',metrics=out,
        complete_contributor_support=True,source_qualification=False,scientific_acceptance=False,
        metric_frame=frame,slope_cells=int(slope_values.size),detrend_chart=chart,
        relief_definition='1000 m meridian by centre-parallel angular box; bilinear clipped boundaries',
        segment_definition='complete meridian and parallel segments; bilinear endpoints at physical lags',
        unmeasured=['drainage_density','spectral_beta','interfluve_shape','novelty','full_district_morphology'])

