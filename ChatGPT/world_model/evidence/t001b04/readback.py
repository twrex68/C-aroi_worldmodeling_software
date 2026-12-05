"""Trace the saved B terrain and compare both saved stages against both oracles."""
import argparse
from pathlib import Path
import numpy as np
from world_model.evidence.pr21 import verify as audit
from world_model.evidence.t001a04.replay import compare_bits
from world_model.harness.native_release import active_input
from world_model.harness.replay_release import digest, read, require
from world_model.manufactured_join import inputs
from world_model.obligations import declared
from world_model.safe_io import write_new_json


def verify(root, out):
    declared.require_inside('lp', [4085, 3757, 4095, 3765], root=root)
    _, control, receipt = active_input(root,out)
    folder = Path(__file__).resolve().parent
    from world_model.harness.ticket_budget import QUEUE
    ticket = next(t for t in read(QUEUE)['tickets'] if t['id']=='LP-T001B')
    successful = [key.split('/')[1] for key,entry in ticket['job_receipts'].items()
                  if key.startswith('t001b04/small_') and entry['state']=='settled'
                  and (folder/key.split('/')[1]/'out/RESULT.json').is_file()]
    comparison, = successful
    published = folder/comparison/'out'
    evidence = root/'ChatGPT/world_model/evidence'
    history = read(evidence/'jn21/PREFLIGHT.json')
    def frozen(rel):
        path = evidence/rel
        return audit.pinned(path, history['pinned'][path.relative_to(root).as_posix()])
    source = audit.pack(frozen('pr21/baseline_r1/out/INPUT_east_small.npz'))
    owner = read(folder/(comparison+'_owner.result.json'))
    require(owner['exit_code'] == owner['accounting']['active_processes'] == 0
            and read(published/'RESULT.json')['replay_input'] == receipt, 'Comparison did not settle with this input')
    native = np.load(published/'PLAIN.npy', allow_pickle=False)
    oracle = np.load(frozen('pr21/repair_r2/out/REPAIR_east_small_HEIGHT.npy'), allow_pickle=False)
    s = folder.parent/'t001s04/small_r1/w/east_small_forward/PLAIN.npy'
    compare_bits('S saved PLAIN', native, np.load(s, allow_pickle=False))
    identities = {}
    with np.load(frozen('pr21/repair_r2/out/REPAIR_east_small_LIMITS.npz'), allow_pickle=False) as limits:
        for name, expected in [('PLAIN',oracle),('lower_m',limits['lower']),('upper_m',limits['upper'])]:
            file = published/(name+'.npy')
            field = np.load(file, allow_pickle=False)
            compare_bits(name+' archived', field, expected)
            compare_bits(name+' direct', field, np.load(published/('direct_'+name+'.npy'), allow_pickle=False))
            require(field.dtype == np.float64, 'Expected native float64')
            identities[name] = digest(file)
    require(identities['PLAIN'] == receipt['plain_npy_sha256'] == digest(s), 'PLAIN NPY identity differs')
    exits = {int(i):dict(target_chart_yx=yx.tolist(),terminal_context_id=int(t)) for i,yx,t in zip(
        source['exit_local_ids'],source['exit_chart_target_yx'],source['exit_terminal_context_ids'],strict=True)}
    c2 = read(frozen('rc21/bind_r1/out/C2.json'))
    with np.load(frozen('rc21/verify_r3/out/OUTSIDE.npz'), allow_pickle=False) as ext:
        metrics = list(audit.position_metrics(c2,source['bounds'],390,ext['native_origin']))
    bounds = audit.inward_limits(source['base'],source['context'],source['distance_m'],inputs(root)['plain'])
    y0, _, x0, _ = map(int, source['bounds'])
    result = audit.inspect_native(native,source,*bounds,metrics,exits,(y0,x0+390))
    old = read(frozen('pr21/verify_r2/out/VERIFY.json'))['bounded_fixtures']['east_small']['repaired']
    require(result['passed'] and result['float64'] == old['float64'], 'Archived physical D8 or limit check differs')
    routes = result['float64']['routing']
    require(routes['destination_counts']['declared_boundary_exit'] == dict(origins=96000, terminals=141),
            'Wrong cell or exit count')
    write_new_json(out/'READBACK.json', dict(passed=True, case='east_small', files=identities, cells=native.size,
        exits=len(exits), fixed_cells_exact=result['float64']['limits']['fixed_bit_exact'],
        archived_placement=control['historical']['archived_front'], control_sha256=receipt['control_sha256'],
        direct_and_frozen_stages_exact=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key, required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    try:
        verify(args.root, args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf8')
        raise
