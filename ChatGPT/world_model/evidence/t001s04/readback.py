"""Independently reopen a settled crop and trace its saved native elevation."""
import argparse
import hashlib
from pathlib import Path

import numpy as np

from world_model.evidence.pr21 import verify as audit
from world_model.evidence.t001a04.replay import compare_bits
from world_model.frozen_replay import component_input
from world_model.frozen_replay_controls import canonical_bytes, declaration, read_control
from world_model.harness import replay_release as scope
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.manufactured_join import inputs
from world_model.safe_io import write_new_json


def verify(size):
    job = size+'_r1'
    folder = scope.DIRECTORY
    root = scope.PRIMARY
    evidence = root/'ChatGPT/world_model/evidence'
    pr = evidence/'pr21'
    case = 'east_'+size
    history = scope.read(evidence/'jn21/PREFLIGHT.json')
    expected = history['bounded_native_dispatch'][case]
    owner = scope.read(folder/(job+'_owner.result.json'))
    assert owner['state'] == 'WORKER_EXITED' and owner['exit_code'] == owner['accounting']['active_processes'] == 0
    start = scope.read(folder/(job+'_owner.start.json'))
    cmd = scope.command_for(job)
    assert start['command'] == cmd[cmd.index('--')+1:]
    assert scope.digest(folder/(job+'_source.py')) == scope.digest(scope.MODEL/'frozen_replay.py')
    control, receipt = read_control(root, size, declaration(size))
    for suffix in ('precheck','owner'):
        gate = scope.read(folder/(job+'_'+suffix+'.obligations.json'))
        assert gate['allowed'] and not gate['execution_held'] and gate['refusals'] == []
        assert gate['release']['release_sha256'] == scope.RELEASE_SHA256 and gate['replay_input'] == receipt
    result = scope.read(folder/job/'out/RESULT.json')
    assert result['historical_comparison'] == expected and result['replay_input'] == receipt
    assert result['archived_placement'] == control['historical']['archived_front']
    saved = pr/'baseline_r1/out'/('INPUT_'+case+'.npz')
    source = audit.pack(audit.pinned(saved, history['pinned'][saved.relative_to(root).as_posix()]))
    exits = {int(index): dict(target_chart_yx=yx.tolist(), terminal_context_id=int(terminal))
             for index, yx, terminal in zip(source['exit_local_ids'], source['exit_chart_target_yx'],
                                             source['exit_terminal_context_ids'], strict=True)}
    y0, _, x0, _ = map(int, source['bounds'])
    c2 = scope.read(evidence/'rc21/bind_r1/out/C2.json')
    with np.load(evidence/'rc21/verify_r3/out/OUTSIDE.npz', allow_pickle=False) as exterior:
        metrics = list(audit.position_metrics(c2, source['bounds'], 390, exterior['native_origin']))
    limits = audit.inward_limits(source['base'], source['context'], source['distance_m'], inputs(root)['plain'])
    oracle = scope.read(pr/'verify_r2/out/VERIFY.json')['bounded_fixtures'][case]['repaired']['float64']
    orders = {}
    for order in ('forward','reverse','restart'):
        directory = folder/job/'w'/(case+'_'+order)
        historical = evidence/'jn21/preflight_r1/w'/directory.name
        components = {}
        for panel, district in [('FRONT', 'LP-E008'), ('PLAIN', 'LP-E024')]:
            path = directory/(panel+'.npy')
            old = historical/path.name
            arr = np.load(path, allow_pickle=False)
            compare_bits(order+' '+panel, arr, np.load(old, allow_pickle=False))
            record = scope.read(path.with_suffix('.json'))
            signed = record.pop('replay_input')
            assert signed == component_input(control, receipt, district) == result['dispatch_inputs'][order][district]
            assert record == scope.read(old.with_suffix('.json'))
            assert record['sha256'] == scope.digest(path) == scope.digest(old)
            components[district] = dict(file=path.relative_to(folder).as_posix(),
                sha256=record['sha256'], receipt_sha256=scope.digest(path.with_suffix('.json')))
        # PLAIN is the final component opened above. Trace it from disk on the registered D8 geometry.
        checked = audit.inspect_native(arr, source, *limits, metrics, exits, (y0, x0+390))
        assert checked['passed'] and checked['float64'] == oracle
        routes = checked['float64']['routing']
        assert routes['destination_counts']['declared_boundary_exit'] == dict(terminals=len(exits), origins=arr.size)
        orders[order] = dict(components=components, cells=arr.size, exits=len(exits),
            exit_arcs_sha256=hashlib.sha256(canonical_bytes(routes['exit_arcs'])).hexdigest(),
            fixed_cells_exact=checked['float64']['limits']['fixed_bit_exact'])
    return dict(passed=True, case=case, control_sha256=receipt['control_sha256'],
        plain_npy_sha256=expected['reproduced_npy_sha256'], orders=orders,
        rebuilt_after_interruption=expected['rebuilt_after_interruption'], owner_seconds=owner['elapsed_seconds'],
        archived_placement=receipt['archived_front'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('size', choices=['small','large'])
    size = parser.parse_args().size
    output = scope.DIRECTORY/(size+'_readback.json')
    result = verify(size)
    with locked_queue(QUEUE) as queue:
        ticket = scope.job_scope(queue, size+'_r1')
        entry = ticket['job_receipts'][scope.ROUND+'/'+size+'_r1']
        assert entry['state'] == 'settled' and entry['elapsed_seconds'] == result['owner_seconds']
        write_new_json(output, result)
        ticket[size+'_readback_sha256'] = scope.digest(output)
    print(result['case'], result['plain_npy_sha256'], result['orders']['restart']['cells'], result['orders']['restart']['exits'])
