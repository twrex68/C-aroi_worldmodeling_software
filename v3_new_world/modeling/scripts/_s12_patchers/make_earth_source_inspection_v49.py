"""Extend inspector48 with saved-fit/near-flat source attribution.
REUSE CHECK: exact six-source terrain/registered imagery renderer48. Same
physical scale/light. Highlight measured path; no terrain editing or AI image.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v48.py').read_text(encoding='utf-8');start=old.index('def inspect_recomposed25():');end=old.index("if '--recomposed25' in sys.argv:",start);part=old[start:end]
def ch(a,b):
 global part
 assert part.count(a)==1,a;part=part.replace(a,b)
ch("    a=ap.parse_args();", "    ap.add_argument('--fit-analysis')\n    a=ap.parse_args();")
ch("assert sha(check/'projection.npz')==r['projection_sha256'];assert sha(src/'source_field.npz')==r['source_field_sha256']", "assert sha(src/'source_field.npz')==r['source_field_sha256']\n    fitted=Path(a.fit_analysis) if a.fit_analysis else None;payload=fitted/'fitted.npz' if fitted else check/'projection.npz';assert sha(payload)==r['fitted_sha256' if fitted else 'projection_sha256']\n    fitinfo=read(fitted/'READBACK.json') if fitted else None")
ch("with np.load(check/'projection.npz') as f:","with np.load(payload) as f:")
ch("    rows=[]", """    if fitted:
        path=np.array(r['longest_near_flat_course_yx']);xy=[(20+(x+.5)*scale,100+(y+.5)*scale) for y,x in path];d.line(xy,fill='#d7191c',width=4)
        d.rectangle((1570,395,2395,795),fill='white')
        notes=['Constrained source-method fit; no physical erosion.',f'{r["valid_cells"]:,} cells reach the test outlet.',f'Longest near-numeric reach: {r["longest_connected_near_flat_m"]:.1f} m.', 'Red line marks that reach in terrain and imagery.','One interior terminal is the intended fixture outlet.','Source imprint, natural joins and regional variety','remain unqualified. Guadalete broader support unknown.','Earth row is centred on the marked source course.']
        for k,t in enumerate(notes):d.text((1580,410+k*34),t,font=small,fill='black')
    rows=[]""")
# Existing generic notes must not claim an unconstrained fit or absent fields.
ch("    notes=[f'{r[\"valid_cells\"]:,}", "    if fitted:r=dict(r,interior_raw_pit_cells=r['raw_interior_pits'],prescribed_nondescending_edges=0,prescribed_edges=fitinfo['prescribed_edges'])\n    notes=[f'{r[\"valid_cells\"]:,}")
ch("        cy,cx=int(cy),int(cx)", """        if fitted:
            course_source=(path+origin-u['shift_yx'])@np.array(u['rotation']);inside_source=(course_source[:,0]>=0)&(course_source[:,1]>=0)&(course_source[:,0]<earth.shape[0])&(course_source[:,1]<earth.shape[1]);mine=field['owner'][path[:,0],path[:,1]]==u['unit_id']
            if mine.any():
                center=course_source[mine].mean(axis=0);ys,xs=np.nonzero(centres);k=int(np.argmin((ys-center[0])**2+(xs-center[1])**2));cy,cx=int(ys[k]),int(xs[k])
        cy,cx=int(cy),int(cx)""")
ch("        metric=next(x for x in r['references']", """        if fitted and mine.any():
            local=course_source-np.array([y0,x0]);good=(local[:,0]>=0)&(local[:,1]>=0)&(local[:,0]<204)&(local[:,1]<204)&mine
            for col in range(3):
                for k in range(len(local)-1):
                    if good[k] and good[k+1]:
                        line=[(left+col*385+(float(x)+.5)*360/204,top+75+(float(y)+.5)*360/204) for y,x in local[k:k+2]];d.line(line,fill='#d7191c',width=3)
        metric=next(x for x in r['references']""")
ch("'Whole-tributary source recomposition | six approved fine GIS references | NOT Cëaroi terrain'", "('Fitted source recomposition | near-flat course diagnosis | NOT Cëaroi terrain' if fitted else 'Whole-tributary source recomposition | six approved fine GIS references | NOT Cëaroi terrain')")
new=old[:start]+part+old[end:];ast.parse(new);dest=p/'_scratch/earth_source_inspection_20261031_v49.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
