"""Report which producer each runner stage executes, without importing or running the runner.

Example (repository root):
  python -B ChatGPT/world_model/tools/runner_bindings_v1.py \
      v3_new_world/modeling/scripts/c1_s12_medium_chain_v59.py \
      --manifest ChatGPT/world_model/profiles/lp_production_manifest_v1.json

Static evidence only: no terrain run, no integration claim, no acceptance.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from world_model.runner_bindings import compare_manifest, extract_file  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('runner', type=Path)
    parser.add_argument('--manifest', type=Path, help='production manifest whose candidate_path entries are compared')
    parser.add_argument('--out', type=Path, help='write JSON here (refuses to overwrite)')
    args = parser.parse_args(argv)
    doc = extract_file(args.runner)
    if args.manifest:
        doc['manifest_comparison'] = compare_manifest(doc, json.loads(args.manifest.read_text(encoding='utf-8')))
    text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
    if args.out:
        with args.out.open('x', encoding='utf-8', newline='\n') as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    if args.manifest:
        for row in doc['manifest_comparison']:
            mark = 'runner can execute' if row['runner_can_execute_candidate'] else 'not executed by runner'
            print(f"{row['stage']:<12} {row['candidate']:<40} {mark}", file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
