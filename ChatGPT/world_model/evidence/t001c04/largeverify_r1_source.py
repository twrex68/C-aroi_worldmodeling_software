"""Reopen both constructor owners and independently route every saved plain."""
import argparse
import hashlib
from pathlib import Path
import traceback

import numpy as np
from world_model.evidence.pr21 import verify as audit
from world_model.evidence.t001a04.replay import compare_bits
from world_model.frozen_replay import component_input
from world_model.frozen_replay_controls import canonical_bytes
from world_model.harness import dispatch_release as scope
from world_model.harness.replay_release import digest, read, require
from world_model.manufactured_join import FRONT, PLAIN, inputs
from world_model.safe_io import write_new_json


def verify(root, work, out):
    size, control, receipt = scope.active_input(root, work, out)
    case = receipt['case']
    evidence = root/'ChatGPT/world_model/evidence'
    prior = read(evidence/'jn21/PREFLIGHT.json')
    def frozen(rel):
        path = evidence/rel
        return audit.pinned(path, prior['pinned'][path.relative_to(root).as_posix()])

    source = audit.pack(frozen('pr21/baseline_r1/out/INPUT_'+case+'.npz'))
    repair = 'pr21/repair_r2/out/REPAIR_'+case
    height = np.load(frozen(repair+'_HEIGHT.npy'), allow_pickle=False)
    stages = audit.pack(frozen(repair+'_LIMITS.npz'))
    old = read(frozen('pr21/verify_r2/out/VERIFY.json'))['bounded_fixtures'][case]['repaired']['float64']
    historical = prior['bounded_native_dispatch'][case]
    require(historical['rebuilt_after_interruption'] == [PLAIN], 'Unexpected frozen restart')
    s = read(scope.S/(size+'_readback.json'))
    witness = control['historical']['archived_front']
    require(witness == s['archived_placement'] == receipt['archived_front'] and witness['status'] == 'fail'
            and witness['expected_bearing_deg'] == 270 and witness['front_placement']['observed_bearing_deg'] == 90,
            'Wrong-side witness differs')
    y0, y1, x0, _ = map(int, source['bounds'])
    west = np.load(frozen('ja21/candidate_r1/out/FRONT.npy'), mmap_mode='r', allow_pickle=False)[y0:y1,312:390]
    exits = {int(i):dict(target_chart_yx=t.tolist(),terminal_context_id=int(label)) for i,t,label in zip(
             source['exit_local_ids'],source['exit_chart_target_yx'],source['exit_terminal_context_ids'],strict=True)}
    c2 = read(frozen('rc21/bind_r1/out/C2.json'))
    with np.load(frozen('rc21/verify_r3/out/OUTSIDE.npz'), allow_pickle=False) as ext:
        metric = list(audit.position_metrics(c2, source['bounds'], 390, ext['native_origin']))
    limits = audit.inward_limits(source['base'],source['context'],source['distance_m'],inputs(root)['plain'])
    first = scope.DIRECTORY/(size+'_r1')/'out'
    resume = scope.DIRECTORY/(size+'resume_r1')/'out'
    orders = {}
    for order, directory, built in [('forward',first,[FRONT,PLAIN]),('reverse',first,[PLAIN,FRONT]),
                                    ('interrupted',first,[FRONT]),('restart',resume,[PLAIN])]:
        run = read(directory/'RESULT.json')
        require(run['passed'] and run['replay_input'] == receipt and run['archived_placement'] == witness,
                'Constructor crop receipt differs')
        rec = run['orders'][order]
        folder = directory/order
        files = {f.name:digest(f) for f in folder.iterdir()}
        require(rec['built'] == built and files == rec['files'], 'Saved journal differs: '+order)
        expected = s['orders']['restart' if order == 'interrupted' else order]
        fields = {'FRONT':west}
        if order != 'interrupted':
            fields.update(PLAIN=height, lower_m=stages['lower'], upper_m=stages['upper'],
                          JOINED=np.column_stack((west,height)))
        required = {k+'.npy' for k in fields} | ({'FRONT.json'} if order == 'interrupted' else {'FRONT.json','PLAIN.json'})
        require(set(files) == required, 'Unexpected saved field inventory: '+order)
        for name, oracle in fields.items():
            field = np.load(folder/(name+'.npy'), allow_pickle=False)
            compare_bits(order+' '+name, field, oracle)
            if name in ('FRONT','PLAIN'):
                district = FRONT if name == 'FRONT' else PLAIN
                ref = expected['components'][district]
                path = scope.S/ref['file']
                compare_bits(order+' S '+name, field, np.load(path, allow_pickle=False))
                doc = read(folder/(name+'.json'))
                signature = component_input(control, receipt, district)
                require(digest(path) == ref['sha256'] == doc['sha256'] == files[name+'.npy']
                        and digest(path.with_suffix('.json')) == ref['receipt_sha256']
                        and doc['replay_input'] == signature, 'Signed component differs: '+name)
                compare = dict(doc)
                if district == PLAIN:
                    require(compare.pop('method') == 'network_first_native'
                            and compare.pop('producer') == 'l3_plains_stage_v154'
                            and compare.pop('parent_array_sha256') == hashlib.sha256(source['parent'].tobytes()).hexdigest()
                            and compare['sidecars'] == {k:files[k] for k in ('lower_m.npy','upper_m.npy')},
                            'Native method, parent or bounds differ')
                    compare['sidecars'] = {}
                require(compare == read(path.with_suffix('.json')), 'Historical component receipt differs')
        if order == 'interrupted':
            orders[order] = dict(files=files, built=built)
            continue
        if order == 'restart':
            require(all(files[k] == v for k,v in orders['interrupted']['files'].items()),
                    'Resume modified the saved front')
        actual = np.load(folder/'PLAIN.npy', allow_pickle=False)
        checked = audit.inspect_native(actual,source,*limits,metric,exits,(y0,x0+390))
        routes = checked['float64']['routing']
        counts = dict(origins=historical['cells'],terminals=historical['declared_exits_reproduced'])
        arc_hash = hashlib.sha256(canonical_bytes(routes['exit_arcs'])).hexdigest()
        require(checked['passed'] and checked['float64'] == old and routes['every_origin_served']
                and routes['destination_counts']['declared_boundary_exit'] == counts
                and routes['verified_declared_exit_arcs'] == len(exits) and arc_hash == expected['exit_arcs_sha256']
                and files['PLAIN.npy'] == historical['reproduced_npy_sha256'] == receipt['plain_npy_sha256'],
                'Physical D8 trace, exit assignment or frozen identity differs: '+order)
        orders[order] = dict(files=files, built=built, cells=routes['served_origins'], exits=len(exits),
            unserved=routes['unserved_origins'], fixed_exact=checked['float64']['limits']['fixed_bit_exact'],
            exit_arcs_sha256=arc_hash)
    return dict(passed=True,case=case,orders=orders,plain_npy_sha256=receipt['plain_npy_sha256'],
                archived_placement=witness,control_sha256=receipt['control_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    args = parser.parse_args()
    args.out.mkdir()
    try:
        write_new_json(args.out/'RESULT.json', verify(args.root,args.work,args.out))
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf8')
        raise
