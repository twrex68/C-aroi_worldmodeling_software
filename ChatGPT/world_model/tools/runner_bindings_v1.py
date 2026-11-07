"""Report static producer selections without importing or running the runner.

Example (repository root):
  python -B ChatGPT/world_model/tools/runner_bindings_v1.py \
      v3_new_world/modeling/scripts/c1_s12_medium_chain_v59.py \
      --manifest ChatGPT/world_model/profiles/lp_production_manifest_v1.json \
      --producer-root v3_new_world/modeling/scripts --stage-alias uplift=stageC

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
    parser.add_argument('--producer-root', help='explicit repository-relative command directory; otherwise path identity is unresolved')
    parser.add_argument('--stage-alias', action='append', default=[], metavar='MANIFEST=RUNNER',
                        help='explicit stage alias; repeat for multiple bindings (unmapped IDs match exactly)')
    parser.add_argument('--out', type=Path, help='write JSON here (refuses to overwrite)')
    args = parser.parse_args(argv)
    doc = extract_file(args.runner)
    if args.manifest:
        aliases = {}
        for alias in args.stage_alias:
            if alias.count('=') != 1 or not all(alias.split('=')):
                parser.error('--stage-alias requires MANIFEST=RUNNER')
            manifest_stage, runner_stage = alias.split('=')
            aliases.setdefault(manifest_stage, []).append(runner_stage)
        doc['manifest_comparison'] = compare_manifest(doc, json.loads(args.manifest.read_text(encoding='utf-8')),
                                                      producer_root=args.producer_root, stage_map=aliases)
    text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
    if args.out:
        with args.out.open('x', encoding='utf-8', newline='\n') as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    if args.manifest:
        for row in doc['manifest_comparison']:
            print(f"{row['stage']:<12} {row['candidate']:<40} {row['status']} (not integration proof)", file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
