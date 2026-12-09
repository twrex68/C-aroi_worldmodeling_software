"""Admission for the author's LP-T002-only acknowledgement of the three-close halt."""
from .replay_release import MODEL, REPO, digest, read, require

TICKET = 'LP-T002'
ROUND = 't00205'
DIRECTORY = MODEL / 'evidence' / ROUND
RELEASE = DIRECTORY / 'RELEASE.json'
RELEASE_SHA256 = '20ed4feb3490fbfe0208adb86883402ea1c69da344fe6f2ef32299203202fc39'
PRIOR = MODEL / 'evidence/t001c04'
REPORT = MODEL / 'evidence/tt27/REPORT.md'


def acknowledged(queue, ticket, last_three):
    if (ticket.get('id') != TICKET or ticket.get('status') not in ('queued', 'in_progress')
            or ticket.get('author_release') != RELEASE_SHA256 or ticket.get('depends_on') != ['LP-T001C']
            or queue['cycle'].get('authorized_tickets') != [TICKET]
            or queue['cycle'].get('ceiling') != dict(jobs=12, owner_seconds=1800)
            or not RELEASE.is_file() or digest(RELEASE) != RELEASE_SHA256):
        return False
    spec = read(RELEASE)
    checkpoint = PRIOR / 'checkpoint/CHECKPOINT.json'
    if (last_three != spec['acknowledged_closes'] or digest(checkpoint) != spec['checkpoint_sha256']
            or digest(REPORT) != spec['report_sha256']):
        return False
    prior = next((t for t in queue['tickets'] if t['id'] == spec['prerequisite']), {})
    closed = read(checkpoint)
    return (prior.get('status') == closed['outcome'] == 'pass' and closed['status'] == 'closed'
            and prior['used'] == closed['ticket_used'] and prior['outcome'] == read(PRIOR / 'OUTCOME.json')
            and read(PRIOR / 'READBACK.json')['passed']
            and all(digest(PRIOR / name) == closed['records']['ChatGPT/world_model/evidence/t001c04/' + name]
                    for name in ('READBACK.json', 'OUTCOME.json')))


def check_reservation(ticket, key, wall):
    round_id, job = key.split('/')
    require(ticket['id'] == TICKET and ticket.get('author_release') == RELEASE_SHA256
            and digest(RELEASE) == RELEASE_SHA256 and round_id == ROUND and wall == 120
            and job in ('checks_r1', 'index_r1') and not (DIRECTORY/'checkpoint/CHECKPOINT.json').exists(),
            'Not a prepared T002 reservation')
    manifest = DIRECTORY/'INPUTS.json'
    require(digest(manifest) == ticket.get('input_manifest_sha256')
            and all(digest(REPO/file) == sha for file,sha in read(manifest)['files'].items()),
            'T002 input or command identity changed')
    gate = read(DIRECTORY/(job+'_precheck.obligations.json'))
    declaration = DIRECTORY/('software.json' if job == 'checks_r1' else 'OBLIGATIONS.json')
    require(gate['allowed'] and not gate['refusals'] and gate['declaration'] == read(declaration)
            and gate['registry_sha256'] == digest(MODEL/'obligations/REGISTRY.json'), 'T002 precheck required')
    if job == 'index_r1':
        earlier = ticket.get('job_receipts', {}).get(ROUND+'/checks_r1', {})
        require(earlier.get('state') == 'settled' and read(DIRECTORY/'checks_r1_owner.result.json')['exit_code'] == 0
                and read(DIRECTORY/'checks_r1/out/RESULT.json')['passed'], 'T002 admission checks must pass')
