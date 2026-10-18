"""Run one range of native groups serially; verify each before advancing."""
import argparse
import shutil
import subprocess
import sys

from prepare_carrand_region143_context_v3 import ROOT, E, passed


TOOLS = ROOT / 'ChatGPT/model_update_review_20261009/tools'
MIN_FREE_BYTES = 100 * 1073741824
MAX_REMAINING_GROUP_BYTES = 128 * 1048576


def run(*args):
    result = subprocess.run([sys.executable, *map(str, args)], cwd=ROOT,
                            text=True, capture_output=True)
    if result.stdout.strip():
        print(result.stdout.strip(), flush=True)
    if result.returncode:
        if result.stderr.strip():
            print(result.stderr.strip(), file=sys.stderr, flush=True)
        raise RuntimeError(f'Child exited {result.returncode}: {args}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--from-group', type=int, required=True)
    parser.add_argument('--through-group', type=int, required=True)
    args = parser.parse_args()
    assert 1 <= args.from_group <= args.through_group <= 240
    if args.from_group > 1:
        passed(f'carrand_full_native_group_{args.from_group-1:03d}_verified_v2' if args.from_group > 53 else f'carrand_full_native_group_{args.from_group-1:03d}_verified_v1')
    for number in range(args.from_group, args.through_group+1):
        stem = f'carrand_full_native_group_{number:03d}_v1'
        verified = f'carrand_full_native_group_{number:03d}_verified_v2'
        try:
            passed(verified)
        except FileNotFoundError:
            remaining = 241-number
            needed = MIN_FREE_BYTES + remaining*MAX_REMAINING_GROUP_BYTES
            free = shutil.disk_usage(ROOT).free
            if free < needed:
                raise RuntimeError(f'Disk reserve failed before group {number}: {free} < {needed}')
            try:
                passed(stem)
            except FileNotFoundError:
                run(TOOLS/'prepare_carrand_full_native_rollout_v1.py', '--group', number)
                run(TOOLS/'launch_carrand_scoped_worker_v5.py', '--report', E+stem+'.json')
                passed(stem)
            run(TOOLS/'prepare_carrand_full_native_group_verified_v2.py', '--group', number)
            run(TOOLS/'launch_carrand_scoped_worker_v5.py', '--report', E+verified+'.json')
            passed(verified)
            print(f'GROUP {number:03d}/240 VERIFIED', flush=True)
        else:
            print(f'GROUP {number:03d}/240 ALREADY VERIFIED', flush=True)


if __name__ == '__main__':
    main()
