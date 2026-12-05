"""Bounded pre-reservation checks of paths, imports, journal sizes and Windows ownership."""
import os
from pathlib import Path
import shutil
import sys
import time

from world_model.harness import replay_release as scope
from world_model.harness.ticket_budget import QUEUE
from world_model.safe_io import write_new_json
from world_model.windows_job import WindowsJob


def main():
    directory = scope.DIRECTORY
    primary = scope.PRIMARY
    assert scope.digest(scope.RELEASE) == scope.RELEASE_SHA256
    assert Path(sys.executable) == primary/'ChatGPT/world_model/.venv/Scripts/python.exe'
    assert Path.cwd() == scope.REPO and sys.flags.optimize == 0
    for relative, expected in scope.read(scope.RELEASE)['files'].items():
        assert scope.digest(scope.REPO/relative) == expected, relative
    q = scope.read(QUEUE)
    assert not any(t['status'] == 'in_progress' for t in q['tickets'])
    assert not any(r['state'] == 'pending' for t in q['tickets'] for r in t.get('job_receipts', {}).values())
    jn = scope.MODEL/'evidence/jn21'
    sys.path.insert(0, str(jn))
    import preflight
    import candidate
    from world_model.frozen_replay import archived
    from world_model.evidence.pr21 import verify
    from world_model.manufactured_join import inputs
    assert Path(candidate.__file__) == jn/'candidate.py' and Path(preflight.__file__) == jn/'preflight.py'
    assert Path(archived.__file__) == scope.MODEL/'evidence/t001a04/replay.py'
    assert Path(verify.__file__) == scope.MODEL/'evidence/pr21/verify.py'
    inputs(primary)
    evidence = primary/'ChatGPT/world_model/evidence'
    historical = scope.read(evidence/'jn21/PREFLIGHT.json')
    paths = ['rc21/chart_r2/out/CHART.npz','rc21/verify_r3/out/OUTSIDE.npz','rc21/bind_r1/out/C2.json',
             'ja21/candidate_r1/out/FRONT.npy','pr21/verify_r2/out/VERIFY.json','pr21/repair_r2/out/REPAIR.json',
             'pr21/baseline_r1/out/FIXTURES.json', 'pr21/verify.py']
    def check(path):
        assert scope.digest(path) == historical['pinned'][path.relative_to(primary).as_posix()], path
    for relative in paths:
        check(evidence/relative)
    def size(path):
        return sum(p.stat().st_size for p in path.rglob('*') if p.is_file())
    work = evidence/'jn21/preflight_r1/w'
    cache = size(work/'n')
    journal = {}
    for name in ['east_small','east_large']:
        for relative in ['baseline_r1/out/INPUT_'+name+'.npz', 'repair_r2/out/REPAIR_'+name+'.json',
                         'repair_r2/out/REPAIR_'+name+'_HEIGHT.npy','repair_r2/out/REPAIR_'+name+'_LIMITS.npz']:
            check(evidence/'pr21'/relative)
        journal[name] = sum(size(work/(name+'_'+order)) for order in ['forward','reverse','restart'])
        assert 0 < journal[name] < 25165824-cache-65536
    assert sys.platform == 'win32' and shutil.disk_usage(directory).free > 68719476736 + 2*25165824
    # Probe the actual CreateProcessW/Job Object/venv path with worker imports and argument parsing only.
    cmd = [sys.executable, '-B', str(scope.MODEL/'frozen_replay.py'), '--help']
    with WindowsJob(memory_bytes=4294967296, process_limit=8, cpu_count=4) as owner:
        owner.start(cmd, cwd=scope.REPO, environment=dict(os.environ))
        deadline = time.monotonic()+30
        while owner.accounting()['active_processes'] and time.monotonic()<deadline:
            time.sleep(.1)
        assert owner.accounting()['active_processes'] == 0 and owner.exit_code() == 0
        metrics = owner.accounting()
    write_new_json(directory/'READINESS.json', dict(historical_journal_bytes=journal, historical_cache_bytes=cache,
        headroom_bytes=shutil.disk_usage(directory).free, cpu_count=os.cpu_count(), active_tickets=0,
        expected_orders=['forward','reverse','restart'], owner_import_probe=metrics,
        interpreter=sys.executable, preflight=preflight.__file__, candidate=candidate.__file__,
        historical_verifier=verify.__file__, source_hashes_checked=paths, release_sha256=scope.RELEASE_SHA256))
    print(journal, cache, metrics['active_processes'])


if __name__ == '__main__':
    main()
