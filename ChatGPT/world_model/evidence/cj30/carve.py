"""Build a batch of independent reviewed landward extensions through the 42/19 production carver."""
import argparse
import os
from pathlib import Path
import sys
import tempfile
import traceback

from world_model.obligations import declared
from world_model.safe_io import load_json
from survey import EV, ROUND, WHOLE, save

sys.path.insert(0, str(EV/'ij29'))
from landward import run as build_inland
from drain import fixtures


def run(work, out):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', WHOLE, root=root)
    fixtures()
    spec = load_json(ROUND/'survey_r2/out/CONTACTS.json')
    index = int(out.parent.name.split('_r')[-1]) - 2
    groups, group, count = [], [], 0
    for contact in spec['contacts']:
        if group and count + contact['new_samples'] > 1_750_000:
            groups.append(group)
            group, count = [], 0
        group.append(contact)
        count += contact['new_samples']
    if group:
        groups.append(group)
    ready, holds = [], []
    for contact in groups[index]:
        key = contact['id']
        tile = out/key
        tile.mkdir()
        with tempfile.TemporaryDirectory(dir=work) as temp:
            req = Path(temp)/'contact.json'
            save(req, contact)
            try:
                build_inland(tile, contact_record=req)
            except AssertionError as exc:
                # Only an unmet scalar shape envelope is eligible for a separate fit.
                reason = exc.args[0] if exc.args else None
                if not (isinstance(reason, tuple) and len(reason)==2 and
                        isinstance(reason[0], list) and isinstance(reason[1], dict)):
                    raise
                holds.append(dict(id=key, failed=reason[0], measured=reason[1]))
                continue
        ready.append(key)
    save(out/'BATCH.json', dict(group=index+1, total_groups=len(groups), ready=ready, holds=holds,
        new_samples=sum(load_json(out/k/'BUILD.json')['new_dry_samples'] for k in ready)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True, parents=True)
    try:
        run(args.work,args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

