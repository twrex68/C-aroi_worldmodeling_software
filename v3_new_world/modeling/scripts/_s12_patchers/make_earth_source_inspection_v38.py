"""Update saved-result binding and profile-axis labels in the same inspector.
No new scientific renderer or source sampling. Earlier inspection retained.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];src=p/'_scratch/earth_source_inspection_20261031_v37.py';old=src.read_text(encoding='utf-8');s=old
start=s.index('def inspect_fine_grade():');end=s.index("if '--fine-grade'",start);f=s[start:end]
f=f.replace('holistic_fine_grade_fit_20261103_r2','holistic_fine_grade_fit_20261103_r7').replace('holistic_fine_grade_readback_20261103/','holistic_fine_grade_readback_20261103_r7/').replace('holistic_fine_profile_final_20261103/','holistic_fine_profile_final_20261103_r7/')
f=f.replace('INTERNAL morphology inspection; NOT terrain acceptance','intermediate detail review; NOT final terrain acceptance')
f=f.replace("        if i==5:draw.text((left,bottom+5),'-1000 m                             0                             +1000 m',font=small,fill='black')", "        if i==5:\n          draw.text((left,bottom+5),'-1000 m',font=small,fill='black');draw.text(((left+right)/2-6,bottom+5),'0',font=small,fill='black');draw.text((right-85,bottom+5),'+1000 m',font=small,fill='black')")
f=f.replace("'This correction changes heights by at most 3.90 m. Fidelity, novelty and process gates remain required.'", "f'Latest local correction: at most {read(src/\"READBACK.json\")[\"maximum_change_m\"]:.2f} m. Novelty and process gates remain required.'")
s=s[:start]+f+s[end:];target=p/'_scratch/earth_source_inspection_20261031_v38.py';assert not target.exists();target.write_text(s,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items() if k!='inspect_fine_grade');print(target)
