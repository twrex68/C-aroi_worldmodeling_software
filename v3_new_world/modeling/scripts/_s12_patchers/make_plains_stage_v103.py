"""Repair F102 source reuse accounting; preserve its default scientific path.
REUSE CHECK: existing distinct-neighborhood selector, bounded cover, physical
sampler and observer are retained. This patch repairs frequency/capacity costs;
it does not replace placement, deformation, drainage or the no-copy gate.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];text=(p/'l3_plains_stage_v102.py').read_text(encoding='utf-8')
start=text.index('def prepare_distinct_earth_target_neighbourhoods(');end=text.index('\ndef prepare_holistic_earth_seed(',start)
part=text[start:end]
def change(a,b):
 global part
 assert part.count(a)==1,(a,part.count(a));part=part.replace(a,b)
change('bounded_cover=False, placement_observer=None):',"bounded_cover=False, placement_observer=None, source_reuse_policy='binary'):")
change('    prior_owner=None;domain=free',"""    if source_reuse_policy not in ('binary','frequency_area'):raise ValueError('Unknown source reuse policy')
    # ALL terrain subclasses require 6-12 varied qualified GIS/imagery sources
    # and final connected-morphology/no-copy comparisons. Frequency-aware
    # selection reduces concentration; it does not certify geographic variety.
    prior_owner=None;domain=free""")
change("spatial=[np.zeros(b['height_m'].shape,np.uint16) for b in banks]","spatial=[np.zeros(b['height_m'].shape,np.uint16 if source_reuse_policy=='binary' else np.uint32) for b in banks]")
change("                overlap=np.rint(fftconvolve((spatial[bi]>0).astype(float),footprint[::-1,::-1],mode='valid')).astype(np.int64)","""                if source_reuse_policy=='frequency_area':
                    overlap=_earth_source_reuse_exposure(spatial[bi],footprint)
                else:
                    overlap=np.rint(fftconvolve((spatial[bi]>0).astype(float),footprint[::-1,::-1],mode='valid')).astype(np.int64)""")
change("                candidates.append((int(overlap[oy,ox]),int(uses[bi]),float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter,int(oy),int(ox)))","""                exposure=int(overlap[oy,ox]);capacity=int(whole.size)
                first=exposure/float(footprint.sum()) if source_reuse_policy=='frequency_area' else exposure
                second=uses[bi]/float(capacity) if source_reuse_policy=='frequency_area' else int(uses[bi])
                candidates.append((first,second,float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter,int(oy),int(ox)))""")
change("        footprint=footprints[quarter];spatial[bi][oy:oy+sh,ox:ox+sw]+=footprint","""        footprint=footprints[quarter]
        if source_reuse_policy=='frequency_area':
            previous=spatial[bi][oy:oy+sh,ox:ox+sw]
            overlap_cells=int(np.sum((previous>0)&footprint))
            record.update(source_reuse_policy=source_reuse_policy,
                source_prior_exposure_sum=int(np.sum(previous[footprint],dtype=np.uint64)),
                source_prior_exposure_mean=float(np.mean(previous[footprint])),
                target_area_to_source_capacity_before=float(uses[bi])/bank['height_m'].size,
                eligible_source_cells=int(bank['height_m'].size))
            if previous[footprint].max()==np.iinfo(previous.dtype).max:raise ValueError('Source reuse counter exhausted')
        spatial[bi][oy:oy+sh,ox:ox+sw]+=footprint""")
helper='''def _earth_source_reuse_exposure(counts, footprint):
    """Sum actual prior uses under each physical candidate support footprint.

    ALL terrain subclasses retain 6-12 qualified GIS/imagery references and
    final morphology/no-copy gates. This is selection accounting, not an
    invented realism threshold or a replacement for connected adaptation.
    """
    from scipy.signal import fftconvolve
    u=np.asarray(counts);f=np.asarray(footprint)
    if u.ndim!=2 or f.ndim!=2 or f.dtype.kind!='b' or not f.any():raise ValueError('Physical source footprint required')
    if u.dtype.kind not in 'ui' or np.any(u<0) or any(a<b for a,b in zip(u.shape,f.shape)):raise ValueError('Registered nonnegative source-use counts required')
    if float(u.max())*int(f.sum())>2**52:raise ValueError('Source-use accumulation exceeds exact integer FFT range')
    return np.rint(fftconvolve(u.astype(float),f[::-1,::-1],mode='valid')).astype(np.int64)


'''
text=text[:start]+helper+part+text[end:]
a='context_observer=None, bounded_allocation=False, placement_observer=None):';assert text.count(a)==1
text=text.replace(a,"context_observer=None, bounded_allocation=False, placement_observer=None, source_reuse_policy='binary'):")
a='bounded_cover=bounded_allocation,placement_observer=placement_observer)';assert text.count(a)==1
text=text.replace(a,'bounded_cover=bounded_allocation,placement_observer=placement_observer,source_reuse_policy=source_reuse_policy)')
ast.parse(text);target=p/'l3_plains_stage_v103.py';assert not target.exists();target.write_text(text,encoding='utf-8');print(target)
