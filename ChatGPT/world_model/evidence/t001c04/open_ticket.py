"""Verify immutable prerequisites, bind the C-only release and open under the queue lock."""
import shutil
import subprocess
from world_model.harness import dispatch_release as c, native_release as b
from world_model.harness import harness_dashboard as dashboard
from world_model.harness.queue import run
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.harness.replay_release import digest, read, require
from world_model.safe_io import write_new_json


def main():
    spec = read(c.RELEASE)
    require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=c.REPO,text=True).strip() == spec['prerequisite_commit'],
            'Unexpected checkout revision')
    checkpoint = read(c.B/'checkpoint/CHECKPOINT.json')
    require(all(digest(c.REPO/path) == sha for path,sha in checkpoint['records'].items()),
            'B close, including its opening queue baseline, differs')
    q = read(QUEUE)
    prior = next(t for t in q['tickets'] if t['id'] == b.TICKET)
    require(b.acknowledged(q,prior,read(b.RELEASE)['acknowledged_closes']), 'Historical S prerequisite differs')
    inherited = read(c.B/prior['input_manifest'])['files']
    current = {path:digest(c.REPO/path) for path in inherited}
    # Only these three admission functions gain a C branch. All B construction bytes stay frozen.
    changed = {p for p in current if current[p] != inherited[p]}
    require(changed == {'ChatGPT/world_model/'+p for p in ('harness/ticket_budget.py','harness/replay_release.py',
            'obligations/obligations_gate.py')}, 'Unexpected change to verified B inputs: '+str(changed))
    paths = [c.MODEL/'harness/dispatch_release.py',c.MODEL/'tests/test_dispatch_release.py',
             c.MODEL/'harness/queue.py',c.MODEL/'harness/harness_dashboard.py',
             c.S/'small_readback.json',c.S/'large_readback.json',c.S/'checkpoint/CHECKPOINT.json',
             c.B/'checkpoint/CHECKPOINT.json',c.B/'verify_r1/out/READBACK.json']
    paths += [c.DIRECTORY/name for name in ('dispatch.py','readback.py','checks.py','open_ticket.py','run_job.ps1',
              'OBLIGATIONS.json','small.json','large.json','software.json','RELEASE.json','COMMAND.txt')]
    for path in paths:
        current[path.relative_to(c.REPO).as_posix()] = digest(path)
    manifest = c.DIRECTORY/'INPUTS.json'
    require(shutil.disk_usage(c.DIRECTORY).free > 68719476736 + 8*c.OUTPUT_BYTES, 'Insufficient free disk')
    candidate = next(t for t in q['tickets'] if t['id'] == c.TICKET)
    require(candidate['status'] == 'queued' and not candidate['used']['jobs']
            and not any(t['status']=='in_progress' for t in q['tickets'])
            and dashboard.owner_usage(q) == checkpoint['cycle_usage'], 'Incorrect opening queue or live owner')
    require(c.acknowledged(q,candidate|dict(author_release=c.RELEASE_SHA256),spec['acknowledged_closes']),
            'C prerequisite or release differs')
    write_new_json(manifest, dict(base_revision=spec['prerequisite_commit'], files=dict(sorted(current.items()))))
    with locked_queue(QUEUE) as live:
        require(live == q, 'Queue changed while preparing C')
        t = next(t for t in live['tickets'] if t['id']==c.TICKET)
        t.update(author_release=c.RELEASE_SHA256,input_manifest_sha256=digest(manifest))
    run('open',QUEUE,c.TICKET)
    print('C opened against the verified B close.')


if __name__ == '__main__':
    main()
