"""Repair F105 context ownership after whole-tributary substitution.
REUSE CHECK: F105 prepare_earth_branch_field nearest-footprint ownership;
F104 approved-mask admission. Same compositor and gradient integrator.
No erosion, warp, noise, scale change or alternative production pipeline.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v105.py').read_text(encoding='utf-8')
start=old.index('def prepare_earth_branch_field(');end=old.index('\n@_earth_njit',start);part=old[start:end]
def ch(a,b):
 global part
 assert part.count(a)==1,a;part=part.replace(a,b)
ch('context_collar_cells=None):','context_collar_cells=None, replacement_context=False):')
ch("    units=composition['units'];points", """    if type(replacement_context) is not bool:raise ValueError('Replacement context flag')
    if replacement_context and (not composition.get('source_units_are_recomposed') or context_collar_cells is None or any('eligible' not in b for b in banks)):raise ValueError('Replacement context requires approved masks and explicit substitution history')
    # ALL terrain subclasses require 6-12 fine GIS/image comparisons, natural
    # connections and no-copy checks. Deleted branch ownership must not return
    # through numerical context. New gradients remain original GIS guidance,
    # not a claim of completed adaptation or physical drainage.
    units=composition['units'];points""")
ch('    differences=np.zeros((4,*shape));seed=np.full(shape,np.nan)', '''    differences=np.zeros((4,*shape));seed=np.full(shape,np.nan)
    domain=np.zeros(shape,bool)
    if replacement_context:
        for unit in units:
            local=(target-np.asarray(unit['shift_yx']))@np.asarray(unit['rotation']);sy,sx=local[...,0],local[...,1];a,b,c,d=bounds[unit['unit_id']]
            domain|=(sy>=a+1)&(sx>=c+1)&(sy<b-1)&(sx<d-1)
''')
ch("        footprint=np.zeros(shape,bool);coords=", """        if replacement_context:
            # The numerical output extent stays exact. Any provider may use
            # its AUTHOR-APPROVED surrounding data inside that extent; the old
            # 48-cell comparison collar is not a geographical ownership lock.
            eligible=np.asarray(bank['eligible'],bool);complete=ndimage.binary_erosion(eligible,structure=ndimage.generate_binary_structure(2,1))
            inside=(sy>=1)&(sx>=1)&(sy<z.shape[0]-1)&(sx<z.shape[1]-1);support=np.zeros(shape,bool);support[inside]=complete[sy[inside],sx[inside]]
            removed=np.zeros(z.shape,bool)
            for event in composition['branch_replacement_history']:
                if event['parent_unit']==uid:removed.ravel()[event['removed_source_indices']]=True
            support[inside]&=~removed[sy[inside],sx[inside]];support&=domain
        footprint=np.zeros(shape,bool);coords=""")
ch('    valid=owner>0;gx=',"    valid=owner>0\n    if replacement_context and not np.array_equal(valid,domain):raise ValueError('Removed tributary leaves unsupported context; do not extrapolate or admit holes')\n    gx=")
ch("context_rule='nearest complete source footprint within verified source gradient support',","context_rule=('nearest retained footprint inside approved source support, excluding removed tributary ownership; unchanged output extent' if replacement_context else 'nearest complete source footprint within verified source gradient support'),")
new=old[:start]+part+old[end:];ast.parse(new);dest=p/'l3_plains_stage_v106.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
