"""The numerical section contract from fq21/measure.py, without Earth raster readers."""

import numpy as np

OFFSETS = np.arange(-2000.,2001.,50.)


def section(elev, span):
    """Observable incision below bilateral shoulders, width at half this relief."""
    z = elev[np.abs(OFFSETS)<=span]
    x = OFFSETS[np.abs(OFFSETS)<=span]
    if not np.isfinite(z).all():
        return dict(status="incomplete_numeric_support")
    core = np.flatnonzero(abs(x)<=400)
    floor = core[np.argmin(z[core])]
    if abs(x[floor])==400:
        return dict(status="uncertain_axis_at_search_limit")
    # Use the weaker shoulder so both valley sides can actually enclose the section.
    left = np.median(z[x<=-.75*span])
    right = np.median(z[x>=.75*span])
    depth = min(left,right)-z[floor]
    if depth<=0:
        return dict(status="no_bilateral_relief")
    half = z[floor]+depth/2
    lo = np.flatnonzero(z[:floor]>=half)
    hi = np.flatnonzero(z[floor+1:]>=half)
    if not len(lo) or not len(hi):
        return dict(status="open_section")
    i,j = lo[-1],floor+1+hi[0]
    xl=x[i]+(half-z[i])*(x[i+1]-x[i])/(z[i+1]-z[i])
    xr=x[j-1]+(half-z[j-1])*(x[j]-x[j-1])/(z[j]-z[j-1])
    return dict(status="measured",width_m=float(xr-xl),incision_m=float(depth),floor_offset_m=float(x[floor]),
                floor_m=float(z[floor]),shoulders_m=[float(left),float(right)],half_height_m=float(half))


def agg(samples):
    result={}
    for span in (1000,2000):
        rows=[v["measure"][str(span)] for v in samples if v["measure"][str(span)]["status"]=="measured"]
        result[str(span)] = dict(count=len(rows),attempted=len(samples))
        for key in ("width_m","incision_m"):
            result[str(span)][key]=np.quantile([r[key] for r in rows],[0,.5,1]).tolist() if rows else None
    return result


def add_row(elev, **details):
    return dict(**details,elev_m=[float(v) if np.isfinite(v) else None for v in elev],
                measure={str(span):section(elev,span) for span in (1000,2000)})
