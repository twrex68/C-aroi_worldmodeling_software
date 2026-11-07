"""Repair numerical-edge context admission; replay preserved source selections.
REUSE CHECK: legacy F110 already distinguishes complete cores from censored
boundary context. Bring that distinction into its observed-source opt-in.
No new solver/router/terrain field; preserve all earlier complete cores.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v110.py').read_text(encoding='utf-8');text=old
start=text.index('def _prepare_observed_earth_neighbourhoods(');end=text.index('def prepare_distinct_earth_target_neighbourhoods(',start);h=text[start:end]
h=h.replace('feature_key, placement_observer=None):','feature_key, placement_observer=None, retained=None):',1)
h=h.replace('    records=[]','    resume=[] if retained is None else retained\n    if not isinstance(resume,list):raise ValueError("Observed replay requires recorded selections")\n    records=[]',1)
h=h.replace('        seen=set()','        label_counts=np.bincount(labels.ravel())\n        seen=set()',1)
h=h.replace('np.count_nonzero(labels==label)!=int(core.sum())','int(label_counts[label])!=int(core.sum())')
h=h.replace('def geometry(unit,quarter,point,shift):','def geometry(unit,quarter,point,shift,context_only=False):',1)
before="""        if not core.any() or not free[sl][core].all() or not known[core].all() or np.any(core_owner[sl][core]):return None
        if ndimage.label(core,np.ones((3,3),bool))[1]!=1:return None"""
after="""        if context_only:
            # A numerical crop cannot require a second complete source core.
            # Only surrounding observed context contributes; earlier complete
            # cores remain exact. This is NOT complete receiving-bank evidence.
            if min(point[0]-2,h-3-point[0])>ry and min(point[1]-2,w-3-point[1])>rx:return None
            core=np.zeros(core.shape,bool)
        else:
            if not core.any() or not free[sl][core].all() or not known[core].all() or np.any(core_owner[sl][core]):return None
            if ndimage.label(core,np.ones((3,3),bool))[1]!=1:return None"""
assert before in h;h=h.replace(before,after,1)
a=h.index('        # Scores include real repeated exposure');b=h.index('        unit,quarter,geom=chosen;',a)
normal=h[a:b]
normal=normal.replace("        if chosen is None:raise ValueError('No complete observed landform covers actual target point '+str(point.tolist())+' without clipping an existing core')", """        if chosen is None and not primary:
            for unit in candidates:
                for quarter in range(4):
                    for shift in shifts:
                        geom=geometry(unit,quarter,point,shift,context_only=True)
                        if geom is None:continue
                        iy,ix=point-[geom[2][0].start,geom[2][1].start]
                        if 0<=iy<geom[3].shape[0] and 0<=ix<geom[3].shape[1] and geom[6][iy,ix]:chosen=(unit,quarter,geom);break
                    if chosen is not None:break
                if chosen is not None:break
        if chosen is None:raise ValueError('Observed placement remains unsupported at '+str(point.tolist())+'; no interior clipping or Earth infill permitted')""")
replay="""        replaying=len(records)<len(resume)
        if replaying:
            prior=resume[len(records)]
            units=[u for u in pool if u['bank_index']==prior['bank_index'] and u['label']==prior['source_label'] and u['bbox']==prior['source_window_yxyx']]
            if len(units)!=1:raise ValueError('Replay source identity changed')
            unit=units[0];quarter=prior['quarter_turn'];geom=geometry(unit,quarter,prior['centre_yx'],(0,0),not prior['complete_core'])
            if geom is None:raise ValueError('Replay source ownership changed')
            if [geom[2][0].start,geom[2][0].stop,geom[2][1].start,geom[2][1].stop]!=prior['bbox_yxyx']:raise ValueError('Replay geometry changed')
            rng.bit_generator.state=prior['rng_state_after_selection'];chosen=(unit,quarter,geom)
        else:
"""
h=h[:a]+replay+''.join('    '+line if line.strip() else line for line in normal.splitlines(keepends=True))+h[b:]
h=h.replace('complete_core=True,primary_comparison=primary','complete_core=bool(core.any()),primary_comparison=primary',1)
needle='        records.append(record)';repl="""        if replaying:
            for key,value in record.items():
                if value!=prior[key]:raise ValueError('Replay record changed: '+key)
        records.append(record)"""
assert needle in h;h=h.replace(needle,repl,1)
h=h.replace("primary_cores=len(banks),source_spatial_uses=", "primary_cores=len(banks),censored_boundary_contexts=sum(not r['complete_core'] for r in records),replayed_placements=len(resume),source_spatial_uses=",1)
text=text[:start]+h+text[end:]
text=text.replace("if retained is not None or refresh_mutable_source_gradients:raise ValueError('Observation placement requires a fresh approved target support')", "if refresh_mutable_source_gradients:raise ValueError('Observed replay retains its qualified source gradients')",1)
text=text.replace('primary_centres_yx,feature_key,placement_observer)\n    banks=', 'primary_centres_yx,feature_key,placement_observer,retained)\n    banks=',1)
ast.parse(text);dest=p/'l3_plains_stage_v111.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
