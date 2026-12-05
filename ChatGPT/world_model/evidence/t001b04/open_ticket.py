"""Verify S and bind the B release and prepared workers before opening B."""
from world_model.harness import native_release as b, replay_release as s
from world_model.harness.queue import run
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.safe_io import write_new_json


def main():
    history = s.read(s.RELEASE)
    current = set(history['files'])
    # S's gate is historical. Its receipt retains the hash it executed.
    changed = 'ChatGPT/world_model/obligations/obligations_gate.py'
    for name, sha in history['files'].items():
        if name != changed:
            s.require(s.digest(b.REPO/name) == sha, 'Changed frozen code: '+name)
    for path in [*b.WORKERS.values(), b.RELEASE, b.DIRECTORY/'run_job.ps1', b.DIRECTORY/'software.json',
                 b.DIRECTORY/'OBLIGATIONS.json', b.MODEL/'district_carver.py',
                 b.MODEL/'harness/native_release.py', b.MODEL/'harness/replay_release.py',
                 b.MODEL/'harness/ticket_budget.py', b.MODEL/'tests/test_native_network_producer.py',
                 b.REPO/'v3_new_world/modeling/scripts/l3_plains_stage_v154.py',
                 b.REPO/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v154.py']:
        current.add(path.relative_to(b.REPO).as_posix())
    manifest = b.DIRECTORY/'INPUTS.json'
    write_new_json(manifest,dict(files={name:s.digest(b.REPO/name) for name in sorted(current)}))
    with locked_queue(QUEUE) as q:
        scope = s.read(b.RELEASE)
        t = next(t for t in q['tickets'] if t['id']==b.TICKET)
        c = next(t for t in q['tickets'] if t['id']=='LP-T001C')
        s.require(t['status'] == c['status'] == 'queued' and t['used']['jobs'] == 0, 'Expected unopened B and C')
        t.update(author_release=b.RELEASE_SHA256, needs_author=True, input_manifest_sha256=s.digest(manifest))
        s.require(b.acknowledged(q,t,scope['acknowledged_closes']), 'B prerequisite or halt acknowledgement differs')
        c['needs_author'] = True
    run('open',QUEUE,b.TICKET)
    print('B open, S verified, C held')


if __name__ == '__main__':
    main()
