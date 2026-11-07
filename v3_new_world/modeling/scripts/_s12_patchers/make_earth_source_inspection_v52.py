"""Repair inspector51 image validation and distinguish unknown-water truth.
REUSE CHECK: identical registered rendering; no alternate visual pipeline.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v51.py').read_text(encoding='utf-8');start=old.index('def inspect_gap_cases():');end=old.index("if '--gap-cases' in sys.argv:",start);part=old[start:end]
def change(a,b):
 global part
 assert part.count(a)==1,a;part=part.replace(a,b)
change("ir=read(imdir/'READBACK.json')","ir=read(imdir if imdir.is_file() else imdir/'READBACK.json')")
change("Magenta: ground to hide from the test. Orange: actual drainage course, retained only as independent comparison.","Magenta: test gap. Blue: water / uncertain wet ground, excluded from truth. Orange: raw GIS course for comparison only.")
change("with np.load(c['truth']) as f:z=f['height_m'];hidden=f['hidden'];course=f['course_yx']","with np.load(c['truth']) as f:z=f['height_m'];hidden=f['hidden'];course=f['course_yx'];truth_valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)")
change("src=np.array(Image.open(r['path']).convert('RGB'));st=", "src=np.array(Image.open(r['path']).convert('RGB'));assert src.std(axis=(0,1)).max()>2,'Spatially blank aerial image';st=")
change("xy=[(left+offset+(float(x)+.5)*display_w/w,top+75+(float(y)+.5)*display_h/h) for y,x in course];d.line(xy,fill='#e58e00',width=2)","""xy=[(left+offset+(float(x)+.5)*display_w/w,top+75+(float(y)+.5)*display_h/h) for y,x in course]
            for k in range(len(course)-1):
                if truth_valid[tuple(course[k])] and truth_valid[tuple(course[k+1])]:d.line(xy[k:k+2],fill='#e58e00',width=2)
            for y,x in zip(*np.nonzero(~truth_valid)):
                xx=left+offset+(x+.5)*display_w/w;yy=top+75+(y+.5)*display_h/h;d.rectangle((xx-1,yy-1,xx+1,yy+1),fill='#0099ff')""")
change("f\"Hidden: {c['hidden_cells']:,} cells / {c['hidden_cells']*.000625:.4f} km². Course: {c['raw_course_length_m']/1000:.2f} km.\"", "f\"Test gap: {c['hidden_cells']:,} cells; known ground: {int(np.sum(hidden&truth_valid)):,}. Course: {c['raw_course_length_m']/1000:.2f} km.\"")
change("'Water/roads/structures and observed valley banks require inspection.'", "('Blue areas have no ground-truth claim; source selection remains reviewed.' if not truth_valid.all() else 'Natural valley / banks selected; farm and road context remains visible.')")
new=old[:start]+part+old[end:];ast.parse(new);dest=p/'_scratch/earth_source_inspection_20261031_v52.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
