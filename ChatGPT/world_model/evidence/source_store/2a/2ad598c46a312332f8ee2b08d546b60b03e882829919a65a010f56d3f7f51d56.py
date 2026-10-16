"""Preserve original arithmetic while replacing the complete-context reader."""
import ast
import os
from prepare_carrand_region143_context_v3 import ROOT,T

def output(name,text):
    ast.parse(text)
    with (ROOT/T/name).open('xb') as f:f.write(text.encode('utf-8'));f.flush();os.fsync(f.fileno())

source=(ROOT/T/'carrand_fit_region_native_preparation_v4.py').read_text(encoding='utf-8')
source=source.replace('from carrand_small_preparation_context_v1 import context','from carrand_texture_preparation_context_v1 import operands')
begin=source.index('    f, box, core, _ = context(cfg)');end=source.index('    needed = ',begin)
source=source[:begin]+'''    f,box,core,checks,dom,um,core_mask,wi,up,density=operands(cfg)
    h,w=f['cls'].shape
''' +source[end:]
output('carrand_fit_region_native_preparation_v5.py',source)
source=(ROOT/T/'build_carrand_fit_region_preparation_v4.py').read_text(encoding='utf-8')
source=source.replace('carrand_fit_region_native_preparation_v4','carrand_fit_region_native_preparation_v5')
source=source.replace('PREPARATION_PART_{part}_v4','PREPARATION_PART_{part}_v5').replace('CARRAND_FIT_REGION_PREPARATION_v4','CARRAND_FIT_REGION_PREPARATION_v5')
output('build_carrand_fit_region_preparation_v5.py',source)
source=(ROOT/T/'verify_carrand_fit_region_preparation_v4.py').read_text(encoding='utf-8')
source=source.replace('from carrand_small_preparation_context_v1 import context, CASTS\nfrom carrand_small_region_context_v1 import context as source_context',
    'from carrand_texture_preparation_context_v1 import context, independently_verify_source_context')
begin=source.index('    raw,raw_box,raw_core,_=source_context(cfg)');end=source.index("    own = arrays['owned'];",begin)
source=source[:begin]+'''    checks.update(independently_verify_source_context(cfg,full))
''' +source[end:]
source=source.replace('CARRAND_FIT_REGION_PREPARATION_VERIFIED_v4','CARRAND_FIT_REGION_PREPARATION_VERIFIED_v5')
output('verify_carrand_fit_region_preparation_v5.py',source)
print('Generated v5 preparation, split-output worker and independent verifier; arithmetic statements unchanged.')
