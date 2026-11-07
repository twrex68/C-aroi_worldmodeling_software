"""Extend F108 exact sampling with explicit unavailable observations.
REUSE CHECK: F108 cell/triangle integrators retain their equations. Whole-window
admission remains the legacy default. No Earth-gap reconstruction or infill;
partial source guidance must be completed by qualified actual-target placement.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v108.py').read_text(encoding='utf-8')
a=old.index('@_earth_njit(cache=False)\ndef _earth_cell_mean_kernel(');b=old.index('\ndef sample_earth_cell_means(',a)
kernel=old[a:b].replace('_earth_cell_mean_kernel','_earth_observed_cell_mean_kernel',1)
kernel=kernel.replace('result=np.empty((h-2,w-2));','result=np.full((h-2,w-2),np.nan);')
needle='            integral=0.;area=0.'
assert kernel.count(needle)==1
kernel=kernel.replace(needle,'''            # Conservative rectangle of all source interpolation stencils.
            # Refuse unsupported observations BEFORE reading their heights.
            xmin=min(mapped[y,x,0],np.min(rings[1,:,0]));xmax=max(mapped[y,x,0],np.max(rings[1,:,0]))
            ymin=min(mapped[y,x,1],np.min(rings[1,:,1]));ymax=max(mapped[y,x,1],np.max(rings[1,:,1]))
            x0=int(np.floor(xmin));x1=int(np.floor(xmax))+1;y0=int(np.floor(ymin));y1=int(np.floor(ymax))+1
            if x0<0 or y0<0 or x1>=z.shape[1] or y1>=z.shape[0]:continue
            if not np.all(eligible[y0:y1+1,x0:x1+1]):continue
            integral=0.;area=0.''')
text=old[:b]+ '\n'+kernel+old[b:]
a=text.index('def sample_earth_cell_means(');b=text.index('\ndef plan_earth_seed_placement(',a);part=text[a:b]
part=part.replace('max_source_cells_per_triangle=4096):','max_source_cells_per_triangle=4096,allow_unobserved=False):',1)
needle="    values,amin,amax=_earth_cell_mean_kernel(z,mask,target,source_index,max_source_cells_per_triangle)\n    if not np.isfinite(values).all():raise ValueError('Nonfinite cell means')"
assert part.count(needle)==1
part=part.replace(needle,"""    if type(allow_unobserved) is not bool:raise ValueError('Observation policy must be explicit boolean')
    if allow_unobserved:
        # ALL terrain subclasses require6-12 qualified GIS/image references and
        # final morphology/no-copy comparisons. Unknown beds remain NaN, never
        # zero, interpolation, filled Earth heights or implicit gradient input.
        # Actual-target placement must retain complete landforms and cover every
        # required gradient stencil before a terrain solve can be admitted.
        values,amin,amax=_earth_observed_cell_mean_kernel(z,mask,target,source_index,max_source_cells_per_triangle)
        observed=np.isfinite(values)
        if not observed.any():raise ValueError('No fully observed target cell footprints')
        return values,dict(status='OBSERVED_FOOTPRINT_GUIDANCE_NOT_TERRAIN',
            method='unchanged exact integral on conservatively complete observed stencils',
            observed_cells=int(observed.sum()),unavailable_cells=int((~observed).sum()),
            source_step_m=float(source_step_m),retained_map_slice=[1,-1,1,-1],
            target_cell_area_m2_min_max=[float(amin),float(amax)],embedding=embedding,
            limitations=['Unobserved outputs are NaN; no Earth bed reconstruction or filling.',
                'Complete Cëaroi source/gradient coverage and connected-landform qualification remain required.',
                'The conservative stencil may censor additional cells near oblique exclusions.',
                'Observation validity does not certify naturalness, bank coverage, novelty or final fidelity.'])
    values,amin,amax=_earth_cell_mean_kernel(z,mask,target,source_index,max_source_cells_per_triangle)
    if not np.isfinite(values).all():raise ValueError('Nonfinite cell means')""")
text=text[:a]+part+text[b:];ast.parse(text)
target=p/'l3_plains_stage_v109.py';assert not target.exists();target.write_text(text,encoding='utf-8');print(target)
