"""Retain the failed recorder and adapt its live identity field name."""
from pathlib import Path

directory = Path(__file__).resolve().parent
source = directory / 'record_carrand_native_assembly_plan_v1.py'
text = source.read_text(encoding='utf-8')
old = "release['controller_pid'] == identity['controller_pid']"
assert text.count(old) == 1
text = text.replace(old, "release['controller_pid'] == identity['pid']")
old = "'check_carrand_assembly_admission_v1.py', 'record_carrand_native_assembly_plan_v1.py')]"
assert text.count(old) == 1
text = text.replace(old, "'check_carrand_assembly_admission_v1.py', 'record_carrand_native_assembly_plan_v1.py',\n    'prepare_carrand_assembly_record_v2.py', 'record_carrand_native_assembly_plan_v2.py')]")
old = 'All new work here is small metadata and staged source.'
assert text.count(old) == 1
text = text.replace(old, 'The first recorder stopped before writing documents or staging files because it used the held-boundary identity key controller_pid on the live observer, whose key is pid. The fresh v2 recorder corrects that metadata lookup; the failed source is retained. No numerical worker, array or controller state was changed.\n\n'+old)
with (directory/'record_carrand_native_assembly_plan_v2.py').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(text)
print('record_carrand_native_assembly_plan_v2.py')
