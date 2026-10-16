"""Normalize reference schemas without changing source-export arithmetic."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T,P,E,read,ref
from carrand_durable_metadata_v1 import save

old=T+'export_carrand_preparation_context_v4.py';source=(ROOT/old).read_text(encoding='utf-8')
original=source
helper='''def same_reference(record, canonical):
    assert record['path']==canonical['path'] and record['sha256']==canonical['sha256']
    actual=file_identity(ROOT/canonical['path'])
    assert actual['sha256']==canonical['sha256'] and actual['bytes']==canonical['bytes']
    if 'bytes' in record:assert record['bytes']==actual['bytes']


'''
assert source.count('def worker(report,profile):')==1
source=source.replace('def worker(report,profile):',helper+'def worker(report,profile):')
for key in ('native_bank_control','native_valley_control'):
    text="assert terrain.record['inputs']['%s']==cfg['inputs']['%s']"%(key,key)
    assert source.count(text)==1
    source=source.replace(text,"same_reference(terrain.record['inputs']['%s'],cfg['inputs']['%s'])"%(key,key))
new=T+'export_carrand_preparation_context_v5.py'
with (ROOT/new).open('x',encoding='utf-8',newline='\n') as f:f.write(source)
# Undo exactly the schema adaptation and prove all original source text retained.
restored=source.replace(helper,'')
for key in ('native_bank_control','native_valley_control'):
    restored=restored.replace("same_reference(terrain.record['inputs']['%s'],cfg['inputs']['%s'])"%(key,key),"assert terrain.record['inputs']['%s']==cfg['inputs']['%s']"%(key,key))
assert restored==original
builder=(ROOT/T/'prepare_carrand_uncovered_source_v1.py').read_text(encoding='utf-8')
builder=builder.replace("choices=('hold','plan','export','verify')","choices=('export','verify')")
builder=builder.replace("stem='carrand_uncovered_source_part_%03d_v1'%args.part","stem='carrand_uncovered_source_part_%03d_v2'%args.part")
builder=builder.replace("module='export_carrand_preparation_context_v4'","module='export_carrand_preparation_context_v5'")
builder=builder.replace("'prepare_carrand_uncovered_source_v1','plan_carrand_uncovered_source_v1'","'prepare_carrand_uncovered_source_v1','prepare_carrand_uncovered_source_v2','export_carrand_preparation_context_v5','repair_carrand_context_reference_v5','plan_carrand_uncovered_source_v1'")
with (ROOT/T/'prepare_carrand_uncovered_source_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(builder)
failed=read(E+'carrand_uncovered_source_part_001_v1.json');assert not failed['passed']
save(E+'carrand_source_reference_schema_fix_v1.json',dict(passed=True,failed_receipt=ref(E+'carrand_uncovered_source_part_001_v1.json'),
    failed_worker=ref(E+'carrand_uncovered_source_part_001_v1.work/worker.json'),old_source=ref(old),new_source=ref(new),
    successor_builder=ref(T+'prepare_carrand_uncovered_source_v2.py'),original_arithmetic_source_text_exact_after_reversing_two_reference_checks=True,
    problem='Canonical profile references include verified byte counts; pinned terrain control carries SHA-only references. Strict dict equality rejected identical files before array export.',
    fix='Compare path/SHA and measure actual file bytes against canonical reference. Check any older byte count if present. Preserve old worker, failed receipt and pinned terrain/source control. Use fresh v2 batch paths.',
    source_arrays_changed=False))
print('Prepared source-equivalent exporter v5 and fresh v2 batch admission.')
