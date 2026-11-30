"""Source-only lossless reading views against explicitly read literal baselines."""
import difflib
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json')
def sha(raw): return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE.read_bytes()) == 'b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
    scope = json.loads(SCOPE.read_text(encoding='utf-8'))
    records = scope['first_batch']
    last_read_packet = Path(scope['packets'][43]['path']).read_text(encoding='utf-8')
    last_started_sha = last_read_packet.rsplit('\nSOURCE ', 1)[1].split(' ', 1)[0]
    split = next(i for i, r in enumerate(records) if r['sha256'] == last_started_sha)
    baselines, pending = records[:split], records[split:]
    assert len(baselines) + len(pending) == 106
    cached = {}
    for row in records:
        raw = Path(row['source_capture_path']).read_bytes()
        assert sha(raw) == row['sha256'] and len(raw) == row['bytes']
        text = raw.decode(row['encoding'])
        encoding = row['encoding']
        if encoding == 'utf-8-sig' and not raw.startswith(b'\xef\xbb\xbf'): encoding = 'utf-8'
        assert text.encode(encoding) == raw
        cached[row['sha256']] = (raw, text, text.splitlines(keepends=True), encoding)
    views, packets, part, part_sources = [], [], '', []
    def flush():
        nonlocal part, part_sources
        p = a.out / f'CEAROI_PHYS_LOG_scratch-batch000-continuation-{len(packets):03d}_v1.txt'
        p.write_text(part, encoding='utf-8', newline='')
        packets.append(dict(index=len(packets), path=str(p), sha256=sha(p.read_bytes()), characters=len(part), source_hashes=sorted(set(part_sources))))
        part, part_sources = '', []
    for row in pending:
        raw, text, lines, encoding = cached[row['sha256']]
        best = None
        for base in baselines:
            ratio = difflib.SequenceMatcher(None, cached[base['sha256']][2], lines, autojunk=False).ratio()
            if best is None or ratio > best[0]: best = ratio, base
        ratio, base = best
        base_lines = cached[base['sha256']][2]
        delta = list(difflib.ndiff(base_lines, lines))
        restored = ''.join(difflib.restore(delta, 2))
        assert restored == text and restored.encode(encoding) == raw
        unified = ''.join(difflib.unified_diff(base_lines, lines, fromfile=base['path'], tofile=row['path'], n=3))
        use_delta = ratio >= .45 and len(unified) < .85 * len(text)
        mode = 'COMPLETE_LITERAL_DELTA_FROM_ACTUALLY_READ_BASELINE' if use_delta else 'COMPLETE_FULL_SOURCE_BODY'
        block = '\nSOURCE ' + row['sha256'] + ' ' + row['path'] + '\nMODE ' + mode + '\n'
        if use_delta:
            block += 'BASELINE ' + base['sha256'] + ' ' + base['path'] + '\nEvery changed and removed literal line follows; omitted lines are exactly the read baseline.\n' + unified
        else: block += text
        block += '\nEND_SOURCE ' + row['sha256'] + '\n'
        views.append(dict(path=row['path'], sha256=row['sha256'], mode=mode, baseline_sha256=base['sha256'] if use_delta else None,
                          baseline_path=base['path'] if use_delta else None, exact_raw_reconstruction=True,
                          source_bytes=len(raw), reading_characters=len(block), ratio=ratio))
        while block:
            take=min(len(block),15000-len(part)); part+=block[:take]; block=block[take:]; part_sources.append(row['sha256'])
            if len(part)==15000: flush()
    if part: flush()
    report=dict(scope_path=str(SCOPE),scope_sha256=sha(SCOPE.read_bytes()), actual_read_original_packets=list(range(44)),
                first_incomplete_source=last_started_sha, actual_complete_baselines=len(baselines), remaining_targets=len(pending),
                baseline_records=baselines, views=views, packets=packets, source_only=True,target_imports=0,target_executions=0,world_cells_read=0)
    p=a.out/'CEAROI_PHYS_LOG_scratch-batch000-continuation-index_v1.json';p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(index=str(p),sha256=sha(p.read_bytes()),baselines=len(baselines),targets=len(pending),packets=len(packets),reading_characters=sum(v['reading_characters'] for v in views),delta_targets=sum(v['baseline_sha256'] is not None for v in views))))

if __name__ == '__main__': dispatch(main)
