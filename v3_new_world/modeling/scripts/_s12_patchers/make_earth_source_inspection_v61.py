"""Reuse inspector60: show the corrected receiving-aware source arrangement.
Only annotated source guidance; no scientific or terrain arrays are edited.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]/'_scratch'
old=(p/'earth_source_inspection_20261031_v60.py').read_text(encoding='utf-8')
start=old.index('def inspect_connected_proposal():');end=old.index("if '--connected-proposal' in sys.argv:",start);part=old[start:end]
part=part.replace('Connected GIS arrangement in Cearoi | proposal for height fitting, NOT finished terrain','Receiving-aware GIS arrangement in Cearoi | source guidance, NOT fitted terrain')
part=part.replace('Six observed landscapes; five whole-tributary replacements. Connected source valleys and ridges keep their measured shape.','Six observed landscapes; upstream branches now leave room for the known receiving valley beyond the preserved outlet.')
needle="    palette=['#0066cc'"
assert needle in part
part=part.replace(needle,"""    course=np.array(comp['receiving_context']['coordinates_yx'])-origin
    path=[(20+(x+.5)*scale,135+(y+.5)*scale) for y,x in course]
    d.line(path,fill='#00b6ff',width=4)
    for px,py in (path[0],path[-1]):d.ellipse((px-6,py-6,px+6,py+6),fill='yellow',outline='black',width=2)
    palette=['#0066cc'""")
part=part.replace("'Root and five attachments differ from prior proposal.'","'Cyan: observed receiving course; no upstream overlap.'")
part=part.replace("'Different connections are not final novelty proof.'","'Yellow ends: preserved outlet / last observed section.'")
part=part.replace("'Joins, banks and physical drainage remain unqualified.'","'Full banks, continuation and final novelty still open.'")
part=part.replace('Question: does this connected arrangement retain the valleys, ridges and variety you want to build on?','Question: does this receiving-aware arrangement retain the valleys, ridges and variety for continued qualification?')
part=part.replace('Review of source organization only. Actual 25 m sampling, natural joins, receiving banks, drainage and final no-copy checks still must pass.','Review of source organization only. Cyan is adaptable Earth guidance, not an authored river. Sampling, banks, drainage and no-copy checks remain.')
text=old[:start]+part+old[end:];ast.parse(text)
dest=p/'earth_source_inspection_20261031_v61.py';assert not dest.exists();dest.write_text(text,encoding='utf-8')
print(dest)
