"""Independent audit of spill exceptions through their full downstream paths."""
from pathlib import Path
import numpy as np


def raw_direction(z, outlets):
    h, w = z.shape
    cells = np.arange(z.size).reshape(z.shape)
    receiver = cells.copy()
    steepest = np.zeros_like(z)
    # Production resolves equal slopes by north, south, west, east, then diagonals.
    for dy, dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
        row = slice(max(0,-dy), min(h,h-dy))
        col = slice(max(0,-dx), min(w,w-dx))
        target = (slice(row.start+dy,row.stop+dy), slice(col.start+dx,col.stop+dx))
        slope = (z[row,col] - z[target]) / np.hypot(dy,dx)
        choose = (slope > steepest[row,col]) & ~outlets[row,col]
        receiver[row,col][choose] = cells[target][choose]
        steepest[row,col][choose] = slope[choose]
    return receiver.ravel()


def audit(parent, child):
    with np.load(parent, allow_pickle=False) as a, np.load(child, allow_pickle=False) as b:
        za, zb = ((f['bedrock_m'] + f['cover_m']) for f in (a,b))
        ra, rb = (f['hydraulic_receiver'].ravel() for f in (a,b))
        sa, sb = (f['water_stage_m'].ravel() for f in (a,b))
        exception = raw_direction(za, a['outlets']) != ra
    # Trace every exception until root or an already completed suffix.
    closure = np.zeros(ra.size, dtype=bool)
    for origin in np.flatnonzero(exception):
        cursor = origin
        while not closure[cursor]:
            closure[cursor] = True
            cursor = ra[cursor]
    wet = np.isfinite(sa)
    rerouted = ra != rb
    raised_or_cut = za.ravel() != zb.ravel()
    switched_stage = ~np.isclose(sa,sb,rtol=0,atol=0,equal_nan=True)
    report = {}
    for label, mask in (('exceptions',exception),('entire_closure',closure),
                        ('wet_closure',closure & wet),('dry_tail',closure & ~exception & ~wet)):
        report[label] = dict(cells=int(mask.sum()), changed_receivers=int((mask & rerouted).sum()),
                             changed_stages=int((mask & switched_stage).sum()),
                             changed_beds=int((mask & raised_or_cut).sum()),
                             max_abs_bed_delta_m=float(np.abs(zb.ravel()-za.ravel())[mask].max(initial=0.)))
    report['all_wet_edges_changed'] = int((wet & rerouted).sum())
    sample = np.flatnonzero(closure & (raised_or_cut|rerouted))[:5]
    report['first_differences'] = [dict(index=int(i),parent_m=float(za.flat[i]),candidate_m=float(zb.flat[i]),
                                          parent_receiver=int(ra[i]),candidate_receiver=int(rb[i])) for i in sample]
    return report

