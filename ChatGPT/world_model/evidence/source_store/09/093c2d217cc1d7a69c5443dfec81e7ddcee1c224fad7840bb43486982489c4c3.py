"""Reuse established geometry/resampling workers with a59-region batch."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T

def output(name,text):
    ast.parse(text)
    with (ROOT/T/name).open('x',encoding='utf-8') as f:f.write(text)

s=(ROOT/T/'measure_carrand_remaining_geometry_v1.py').read_text(encoding='utf-8')
s=s.replace('all63','all59').replace('len(rows)==63','len(rows)==59').replace('CARRAND_REMAINING_GEOMETRY_v1','CARRAND_TEXTURE_GEOMETRY_v1')
output('measure_carrand_texture_geometry_v1.py',s)
s=(ROOT/T/'run_carrand_remaining_fine_v1.py').read_text(encoding='utf-8')
s=s.replace('the63','the59').replace('all63','all59').replace("{'rows_up':63}","{'rows_up':59}").replace('len(rows)==63','len(rows)==59')
s=s.replace('CARRAND_REMAINING_FINE_','CARRAND_TEXTURE_FINE_')
s=s.replace('floor-bearing Region66 measured first.','all original per-region constraint counts retained.')
output('run_carrand_texture_fine_v1.py',s)
print('Prepared59-region orchestration; regional geometry, input resampling and verification code unchanged.')
