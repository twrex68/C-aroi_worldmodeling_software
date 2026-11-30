"""Record the audit authority, freeze the intake and verify generation stopped."""
import collections
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    attachment = Path('C:/Users/Zakalwe/.codex/attachments/9fca6b55-df87-4a9d-a5cd-cb04a76a118b/Pasted text.txt')
    folder = a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30'
    relative = 'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_REF_terrain-audit-request_v1.txt'
    source = a.root/relative
    source.write_bytes(attachment.read_bytes())
    quote = source.read_text(encoding='utf-8')
    project = a.root/'ChatGPT/world_model'
    registry = project/'obligations/REGISTRY.json'
    flat = registry.with_suffix('.csv')
    raw, csvraw = registry.read_bytes(), flat.read_bytes()
    before = json.loads(raw)
    assert len(before['obligations']) == 443
    (a.out/'CEAROI_PHYS_LOG_registry-before_v1.json').write_bytes(raw)
    (a.out/'CEAROI_PHYS_LOG_registry-before_v1.csv').write_bytes(csvraw)
    row = dict(obligation_id='OBL-20261130-FULL-TERRAIN-AUDIT', source_id='AUTHOR-20261130-FULL-TERRAIN-AUDIT',
        date='2026-11-30', sheets=['world', 'lp'], source_file=relative, source_line=1,
        place='Full physical terrain project, one-time evidence and literature audit',
        decision='Pause terrain generation; complete and write Phase A evidence and Phase B literature before gap analysis and architecture; hold the requested author checkpoints. Audit all prior approaches and preserve authored constraints and canon.',
        values=['audit scope L0-L8, full-world GIS-grade 50 m effective terrain',
                'A and B may run in parallel; C waits for both; D waits for C',
                'author checkpoints after A+B, after C, and on D candidates',
                'version, river and ceiling claims require evidence reconciliation',
                'no canon edits or terrain generation during audit'],
        author_verbatim=quote, status='CURRENT', status_reason='Latest audit procedure, not new terrain acceptance or an automatic rewrite of geography.',
        amended_by=None, carrier='STANDING_RULE', carrier_evidence=relative,
        locator=dict(type='bbox', yxyx=[0,0,7572,8192], note='World-wide audit procedure; no numerical geographic modification.'),
        named_artifacts=[relative], cited_in_governing=['AUTHOR-20261130-FULL-TERRAIN-AUDIT'],
        preserves_specific_terrain_rulings=True)
    current = json.loads(raw)
    current['obligations'].append(row)
    rows = current['obligations']
    current['meta']['counts'] = dict(status=dict(collections.Counter(r['status'] for r in rows)),
        carrier=dict(collections.Counter(r['carrier'] for r in rows if r['carrier'])),
        with_machine_locator=sum(bool(r['locator']) for r in rows),
        current_by_sheet=dict(collections.Counter(s for r in rows if r['status']=='CURRENT' for s in r['sheets'])))
    registry.write_bytes((json.dumps(current, indent=1, ensure_ascii=False)+'\n').replace('\n','\r\n').encode())
    header = next(csv.reader(io.StringIO(csvraw.decode())))
    line = io.StringIO(newline='')
    csv.DictWriter(line, fieldnames=header, extrasaction='ignore').writerow(
        dict(row, sheets=' '.join(row['sheets']), values='; '.join(row['values']), has_locator=True))
    flat.write_bytes(csvraw+line.getvalue().encode())
    assert load_json(registry)['obligations'][:-1] == before['obligations']
    with flat.open(encoding='utf-8', newline='') as f:
        csvrows = list(csv.DictReader(f))
    assert len(csvrows) == 444 and csvrows[-1]['author_verbatim'] == quote
    step = dict(previous_registry_sha256=hashlib.sha256(raw).hexdigest(),
        current_registry_sha256=file_identity(registry)['sha256'], prior_counts=before['meta']['counts'],
        prior_serialization=dict(indent=1, ensure_ascii=False, newline='\r\n', trailing_newline=True),
        row_sha256=hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
        obligation_id=row['obligation_id'], source_file=relative, source_line=1,
        source_mode='whole_file', author_verbatim=quote, source_identity=file_identity(source))
    append = project/'obligations/records/CEAROI_PHYS_LOG_audit-registry-append_v1.json'
    write_new_json(append, dict(schema='exact-process-registry-append-chain-v1', steps=[step],
        purpose='One-time full terrain audit; no terrain acceptance, carrier change or geography rewrite.'))
    owners = []
    for path in Path('F:/LP-terrain/ChatGPT/world_model/evidence/nh119').glob('*_owner.result.json'):
        result = load_json(path)
        assert result['accounting']['active_processes'] == 0, path
        owners.append(dict(path=str(path), state=result['state'], exit_code=result['exit_code']))
    head = subprocess.check_output(['git','rev-parse','HEAD'], cwd=a.root, text=True).strip()
    state = subprocess.run(['git','status','--porcelain=v1','--untracked-files=normal'], cwd=a.root,
        text=True, capture_output=True, check=True)
    (a.out/'CEAROI_PHYS_LOG_git-status_v1.txt').write_text(state.stdout+'\nSTDERR:\n'+state.stderr, encoding='utf-8')
    pointer = Path('F:/LP-terrain/restart/reference-work/CURRENT.json')
    value = load_json(pointer)
    value.update(terrain_production_paused=True, source_collection_paused=True,
        author_pause_request_exact='pause, read the articles in this list, and adj',
        registry_sha256=file_identity(registry)['sha256'], work_state='full_terrain_audit_phase_A_B',
        current_work='Phase A evidence inventory and Phase B primary literature. Generation paused. No new architecture before A+B written and author checkpoint.',
        next_action='Complete evidence and literature, then request the mandated A+B checkpoint.',
        audit_request=dict(path=str(source), **file_identity(source)))
    temporary = pointer.with_suffix('.au120-tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    temporary.replace(pointer)
    write_new_json(a.out/'CEAROI_PHYS_LOG_audit-intake_v1.json', dict(head=head,
        attachment=file_identity(attachment), preserved_source=file_identity(source),
        registry=file_identity(registry), append_record=file_identity(append),
        registry_rows=444, all_prior_443_rows_preserved=True, csv_verbatim_readback=True,
        terrain_workers_stopped=True, owners=owners,
        unresolved_prompt_conflicts=['v2 base versus later geography-only candidates',
            'removed hand-drawn rivers versus later mandatory courses', 'literal model-role names unavailable'],
        scope='Evidence and literature only, no architecture proposal or terrain execution.'))
    print('Audit request preserved verbatim; all prior rows unchanged; terrain owners stopped.')


if __name__ == '__main__':
    dispatch(main)
