"""Keep historical line endings while retaining the exact new document text."""
import difflib
import hashlib
import subprocess
from prepare_carrand_region143_context_v3 import ROOT, E
from carrand_durable_metadata_v1 import save

rows = []
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    rel = 'ChatGPT/world_model/'+name; path = ROOT/rel
    old = subprocess.run(['git','show','HEAD:'+rel], cwd=ROOT, check=True, capture_output=True).stdout
    before = path.read_bytes(); old_lines = old.splitlines(keepends=True); new_lines = before.splitlines(keepends=True)
    strip = lambda lines: [line.rstrip(b'\r\n') for line in lines]
    repaired = list(new_lines)
    for op, a, b, c, d in difflib.SequenceMatcher(None, strip(old_lines), strip(new_lines), autojunk=False).get_opcodes():
        if op=='equal':
            repaired[c:d] = old_lines[a:b]
    after = b''.join(repaired)
    assert before.replace(b'\r\n',b'\n')==after.replace(b'\r\n',b'\n')
    path.write_bytes(after)
    rows.append(dict(path=rel, before_sha256=hashlib.sha256(before).hexdigest(), after_sha256=hashlib.sha256(after).hexdigest(),
                     logical_text_unchanged=True, restored_crlf=after.count(b'\r\n')-before.count(b'\r\n')))
save(E+'carrand_document_endings_repair_v1.json', dict(passed=True, documents=rows,
    finding='The stdlib document writer normalized some historical CRLF lines; unchanged historical lines now retain their original endings.',
    superseded_unexecuted_delivery_profile='ChatGPT/world_model/profiles/carrand_texture_admission_delivery_v1.json',
    numeric_data_changed=False))
print(dict(restored_documents=len(rows), logical_text_unchanged=True))
