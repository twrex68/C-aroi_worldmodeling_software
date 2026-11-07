"""Extend the existing compositor with observed receiving-context exclusion.
REUSE CHECK: F119 upstream replacement/collision search, F121 registration,
and 7 November receiving-course overlap diagnosis. This opt-in repairs the
missing receiving side of that search; no new terrain generator or routing
law. Earth courses remain editable proposals, never authored obligations.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'l3_plains_stage_v121.py').read_text(encoding='utf-8')
start=old.index('def compose_earth_branch_units(');end=old.index('\ndef prepare_earth_target_neighbourhoods',start)
part=old[start:end]
def change(a,b):
 global part
 assert part.count(a)==1,a
 part=part.replace(a,b,1)
change('observed_contexts=False, prior_compositions=None):','observed_contexts=False, prior_compositions=None, reserve_observed_receiving=False):')
change('    occupied={(0,0):-1};', '''    if type(reserve_observed_receiving) is not bool:raise ValueError('Explicit receiving-context policy required')
    if reserve_observed_receiving and not (observed_contexts and branch_replacement):raise ValueError('Receiving context requires observed branch replacement')
    receiving_context=None;receiving_reserved=set();receiving_rejections=0
    occupied={(0,0):-1};''')
change('                        if conflict:rejected+=1;continue', '''                        if reserve_observed_receiving and parent is not None:
                            # ALL subclasses require6-12 varied fine GIS/image
                            # comparisons before/after shaping and no copies.
                            # This is a proposed downstream context, NOT a fixed
                            # authored river. Its3x3 stencil is technical support,
                            # not a claim of physical valley/bank width.
                            receiving_conflict=bool(receiving_reserved.intersection(removable)) or any(tuple(q) in receiving_reserved for q in moved)
                            if receiving_conflict:receiving_rejections+=1;continue
                        if conflict:rejected+=1;continue''')
change('        for q in moved:occupied[tuple(q)]=uid', '''        if reserve_observed_receiving and parent is None:
            observed=bank['author_eligible']&~bank['nonterrain_surface_mask']
            safe=ndimage.binary_erosion(observed,np.ones((3,3),bool))
            current=int(receiving[0]*z.shape[1]+receiving[1]);trail=[];seen_receiving=set()
            stop='SOURCE_TERMINAL'
            while current>=0:
                if current in seen_receiving:raise ValueError('Receiving-source cycle')
                seen_receiving.add(current);ny,nx=divmod(current,z.shape[1])
                if not safe[ny,nx]:stop='FIRST_UNAVAILABLE_DERIVATIVE_STENCIL';break
                trail.append([ny,nx]);current=int(recv.ravel()[current])
            if len(trail)<2:raise ValueError('Root has no observed receiving continuation')
            native_course=np.array(trail,int);course=native_course@rotation.T+shift
            receiving_reserved={tuple(q+d) for q in course for d in stencil}
            receiving_context=dict(unit_id=uid,reference_id=bank['id'],source_yx=native_course.tolist(),coordinates_yx=course.tolist(),technical_stencil_radius_cells=1,stop_reason=stop,first_unavailable_source_index=current if stop.startswith('FIRST') else None,authored_route=False,complete_receiving_banks_qualified=False)
        for q in moved:occupied[tuple(q)]=uid''')
change('    if prior_compositions is not None:extra', "    if reserve_observed_receiving:extra.update(receiving_context=receiving_context,receiving_overlap_candidates_rejected=receiving_rejections)\n    if prior_compositions is not None:extra")
text=old[:start]+part+old[end:]
start=text.index('def prepare_earth_branch_field(');end=text.index('\n@_earth_njit',start);part=text[start:end]
# The field's normal nearest-footprint rule includes the known receiving
# course. This changes source guidance only; it cannot certify actual banks.
change("    units=composition['units'];points=np.asarray(graph['coordinates_yx']);corners=[];bounds={}", """    units=composition['units'];points=np.asarray(graph['coordinates_yx']);corners=[];bounds={}
    receiving_context=composition.get('receiving_context')
    def context_points(unit):
        coords=points[np.asarray(graph['unit_ids'])==unit['unit_id']]
        if receiving_context is not None and unit['unit_id']==receiving_context['unit_id']:
            coords=np.vstack((coords,np.asarray(receiving_context['coordinates_yx'],int)))
        return coords""")
part=part.replace("coords=points[np.asarray(graph['unit_ids'])==unit['unit_id']]", "coords=context_points(unit)")
# Keep the helper's base selection nonrecursive.
part=part.replace('    def context_points(unit):\n        coords=context_points(unit)',"    def context_points(unit):\n        coords=points[np.asarray(graph['unit_ids'])==unit['unit_id']]")
change("footprint=np.zeros(shape,bool);coords=points[np.asarray(graph['unit_ids'])==uid]-origin;", "footprint=np.zeros(shape,bool);coords=context_points(unit)-origin;")
text=text[:start]+part+text[end:]
ast.parse(text)
fa=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
a,b=fa(old),fa(text);assert all(v==b[k] for k,v in a.items() if k not in ('compose_earth_branch_units','prepare_earth_branch_field'))
dest=p/'l3_plains_stage_v122.py';assert not dest.exists();dest.write_text(text,encoding='utf-8')
print(dest)
