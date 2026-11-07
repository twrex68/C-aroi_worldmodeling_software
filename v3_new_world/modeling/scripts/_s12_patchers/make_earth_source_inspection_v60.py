"""Correct fitted-view scale/area labels using stored actual target geometry.
Preserve inspector59 and its image; terrain, scientific checks and layout same.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]/'_scratch';old=(p/'earth_source_inspection_20261031_v59.py').read_text(encoding='utf-8')
start=old.index('def inspect_fitted_connected():');end=old.index("if '--fitted-connected'",start);new=old[start:end]
a="d.line((20,1015,20+round(200*scale),1015),fill='black',width=4);d.text((30+round(200*scale),1002),f'5 km | sampled source context {int(field[\"valid\"].sum())*.000625:.2f} km2',font=small,fill='black')"
b="physical=field['target_xy_m'];dx=np.abs(np.gradient(physical[...,0],axis=1));dy=np.abs(np.gradient(physical[...,1],axis=0));area_km2=float(np.sum((dx*dy)[valid])/1e6);bar=5000/float(np.median(dx[valid]));d.line((20,1015,20+round(bar*scale),1015),fill='black',width=4);d.text((30+round(bar*scale),1002),f'5 km | sampled context approximately {area_km2:.2f} km2',font=small,fill='black')"
assert new.count(a)==1;new=new.replace(a,b);text=old[:start]+new+old[end:];ast.parse(text)
dest=p/'earth_source_inspection_20261031_v60.py';assert not dest.exists();dest.write_text(text,encoding='utf-8')
