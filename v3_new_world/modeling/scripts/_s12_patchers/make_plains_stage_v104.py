"""Extend the existing selector to respect approved nonrectangular source masks.
REUSE CHECK: F103 selection, area-mean sampler and complete source windows;
F70 whole-context preservation. No new placer, warp, fitting or erosion.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];text=(p/'l3_plains_stage_v103.py').read_text(encoding='utf-8')
start=text.index('def prepare_distinct_earth_target_neighbourhoods(');end=text.index('\ndef prepare_holistic_earth_seed(',start);part=text[start:end]
def change(a,b):
 global part
 assert part.count(a)==1,(a,part.count(a));part=part.replace(a,b)
change('    core_m=1800.', '''    # ALL terrain subclasses retain 6-12 qualified GIS/image references,
    # connected morphology and no-copy checks before/after shaping. Source
    # rectangles are read context, not permission to consume excluded cells.
    masked=any('eligible' in b for b in banks)
    if masked and not all('eligible' in b for b in banks):raise ValueError('Incomplete approved source-mask inventory')
    admissible=[_earth_eligible_source_windows(b['eligible'],b['height_m'].shape,(sh,sw)) for b in banks] if masked else None
    capacities=[int(np.sum(b['eligible'])) for b in banks] if masked else [b['height_m'].size for b in banks]
    core_m=1800.''')
change("                if record['complete_core']:\n                    oy,ox=map(int,banks[bi]['accepted_window_yx'])\n                else:\n                    indices=np.flatnonzero(overlap==overlap.min());pick=int(indices[int(rng.integers(len(indices)))])\n                    oy,ox=np.unravel_index(pick,overlap.shape)","""                permitted=admissible[bi] if masked else None
                if record['complete_core']:
                    oy,ox=map(int,banks[bi]['accepted_window_yx'])
                    if masked and (not (0<=oy<permitted.shape[0] and 0<=ox<permitted.shape[1]) or not permitted[oy,ox]):raise ValueError('Accepted source core leaves approved complete sampling support')
                else:
                    if masked:
                        if not permitted.any():continue
                        indices=np.flatnonzero(permitted&(overlap==overlap[permitted].min()))
                    else:indices=np.flatnonzero(overlap==overlap.min())
                    pick=int(indices[int(rng.integers(len(indices)))]);oy,ox=np.unravel_index(pick,overlap.shape)""")
change('exposure=int(overlap[oy,ox]);capacity=int(whole.size)','exposure=int(overlap[oy,ox]);capacity=capacities[bi]')
change('            overlap_cells,_,cost,_,bi,quarter,oy,ox=min(candidates)',"            if not candidates:raise ValueError('No approved complete source context for target window')\n            overlap_cells,_,cost,_,bi,quarter,oy,ox=min(candidates)")
change("target_area_to_source_capacity_before=float(uses[bi])/bank['height_m'].size,\n                eligible_source_cells=int(bank['height_m'].size)","target_area_to_source_capacity_before=float(uses[bi])/capacities[bi],\n                eligible_source_cells=capacities[bi]")
change("        footprint=footprints[quarter]\n        if source_reuse_policy", """        footprint=footprints[quarter]
        if masked:
            if not admissible[bi][oy,ox]:raise ValueError('Retained source context leaves approved footprint')
            record['approved_source_window_cells']=int(sh*sw)
            record['approved_source_capacity_cells']=capacities[bi]
        if source_reuse_policy""")
helper='''def _earth_eligible_source_windows(eligible, source_shape, window_shape):
    """Exact full-window inclusion, including interpolation/derivative context.

    A connected graph or bounding rectangle cannot waive a source exclusion.
    This is geometric admission, not a morphology or source-novelty proof.
    """
    e=np.asarray(eligible)
    if e.ndim!=2 or e.dtype.kind!='b' or e.shape!=tuple(source_shape):raise ValueError('Approved source mask registration')
    h,w=map(int,window_shape)
    if min(h,w)<=0 or h>e.shape[0] or w>e.shape[1]:raise ValueError('Complete source context shape')
    integral=np.pad(e.astype(np.int64),((1,0),(1,0))).cumsum(0).cumsum(1)
    counts=integral[h:,w:]-integral[:-h,w:]-integral[h:,:-w]+integral[:-h,:-w]
    return counts==h*w


'''
text=text[:start]+helper+part+text[end:];ast.parse(text);target=p/'l3_plains_stage_v104.py';assert not target.exists();target.write_text(text,encoding='utf-8');print(target)
