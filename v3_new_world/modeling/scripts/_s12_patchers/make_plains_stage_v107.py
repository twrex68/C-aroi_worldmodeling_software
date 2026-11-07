"""Add known non-terrain source-surface admission to the existing F106 line.
REUSE CHECK: F104 exact eligible-window checks and F106 context admission.
Water levels are not bare-earth beds; no bathymetry/shoreline is invented.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v106.py').read_text(encoding='utf-8');new=old
helper='''def _earth_terrain_source_banks(banks):
    """Refine declared terrain eligibility using verified non-bed evidence.

    ALL terrain families need6-12 qualified fine GIS/image examples and final
    morphology/no-copy comparison. Surface-water elevations are not submerged
    terrain. This optional mask excludes KNOWN non-bed cells only; absence of
    a flag never certifies dry terrain, current shorelines or artifact freedom.
    Keep original Earth data and author footprint unchanged. Lake/river-surface
    evidence may remain useful for its own class, but cannot become dry-land
    gradient guidance. Native bed data require their own qualified lineage.
    """
    if not any('nonterrain_surface_mask' in b for b in banks):return banks
    result=[]
    for bank in banks:
        if 'nonterrain_surface_mask' not in bank:result.append(bank);continue
        z=np.asarray(bank['height_m']);bad=np.asarray(bank['nonterrain_surface_mask']);eligible=np.asarray(bank.get('eligible'))
        if bad.shape!=z.shape or bad.dtype.kind!='b' or eligible.shape!=z.shape or eligible.dtype.kind!='b':raise ValueError('Registered boolean source-surface and author-eligibility masks required')
        refined=eligible&~bad
        result.append(dict(bank,eligible=refined,terrain_derivative_support=ndimage.binary_erosion(refined,structure=np.ones((3,3),bool))))
    return result


'''
marker='def compose_earth_branch_units(';assert new.count(marker)==1;new=new.replace(marker,helper+marker)
new=new.replace("    if type(branch_replacement) is not bool", "    banks=_earth_terrain_source_banks(banks)\n    if type(branch_replacement) is not bool",1)
start=new.index('def compose_earth_branch_units(');end=new.index('\ndef prepare_earth_target_neighbourhoods(',start);part=new[start:end];needle='                candidates=[];parents=[]';assert part.count(needle)==1
part=part.replace(needle,"""                if 'nonterrain_surface_mask' in bank:
                    terrain=bank['terrain_derivative_support']
                    if not terrain[all_points[:,0],all_points[:,1]].all():continue
                candidates=[];parents=[]""");new=new[:start]+part+new[end:]
start=new.index('def prepare_earth_branch_field(');end=new.index('\n@_earth_njit',start);part=new[start:end]
part=part.replace("    if type(replacement_context) is not bool", "    banks=_earth_terrain_source_banks(banks)\n    if type(replacement_context) is not bool",1)
needle="        bounds[unit['unit_id']]=(a,b,c,d)";assert part.count(needle)==1
part=part.replace(needle,"""        bank=banks[unit['bank_index']]
        if 'nonterrain_surface_mask' in bank:
            coords=points[np.asarray(graph['unit_ids'])==unit['unit_id']];native=(coords-np.asarray(unit['shift_yx']))@np.asarray(unit['rotation']);terrain=bank['terrain_derivative_support']
            if not terrain[native[:,0],native[:,1]].all():raise ValueError('Selected source branch consumes known non-terrain surface or its derivative support')
        bounds[unit['unit_id']]=(a,b,c,d)""")
needle='        footprint=np.zeros(shape,bool);coords=';assert part.count(needle)==1
part=part.replace(needle,"""        if 'nonterrain_surface_mask' in bank:
            terrain=bank['terrain_derivative_support'];where=np.nonzero(support);support[where]&=terrain[sy[where],sx[where]]
        footprint=np.zeros(shape,bool);coords=""");new=new[:start]+part+new[end:]
start=new.index('def prepare_distinct_earth_target_neighbourhoods(');end=new.index('\ndef prepare_holistic_earth_seed(',start);part=new[start:end];needle='    base=np.asarray(base_m);free=np.asarray(allowed);dx=';assert part.count(needle)==1;part=part.replace(needle,'    banks=_earth_terrain_source_banks(banks)\n    base=np.asarray(base_m);free=np.asarray(allowed);dx=');new=new[:start]+part+new[end:]
ast.parse(new);dest=p/'l3_plains_stage_v107.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
