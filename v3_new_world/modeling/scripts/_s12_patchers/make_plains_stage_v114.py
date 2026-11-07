"""Replay verified durable samples through the existing observed placement path."""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v113.py').read_text(encoding='utf-8');text=old
needle='    resume=[] if retained is None else retained\n    if not isinstance(resume,list):'
repl="    loader=None\n    if isinstance(retained,dict):\n        loader=retained['sample_loader'];retained=retained['placements']\n        if not callable(loader):raise ValueError('Verified sample loader required')\n    resume=[] if retained is None else retained\n    if not isinstance(resume,list):"
assert text.count(needle)==1;text=text.replace(needle,repl,1)
needle='        sampled,sampling=sample_earth_cell_means(z[a:b,c:d],25.,o[a:b,c:d],xy,mapped,allow_unobserved=True,structured_rows=True)'
repl="""        if replaying and loader is not None:
            sampled,sampling=loader(prior)
            if sampled.shape!=(y1-y0+2,x1-x0+2) or sampled.dtype!=np.float64 or sampling!=prior['sampling']:raise ValueError('Retained sampled payload/receipt changed')
        else:
            sampled,sampling=sample_earth_cell_means(z[a:b,c:d],25.,o[a:b,c:d],xy,mapped,allow_unobserved=True,structured_rows=True)"""
assert text.count(needle)==1;text=text.replace(needle,repl,1)
ast.parse(text);dest=p/'l3_plains_stage_v114.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
