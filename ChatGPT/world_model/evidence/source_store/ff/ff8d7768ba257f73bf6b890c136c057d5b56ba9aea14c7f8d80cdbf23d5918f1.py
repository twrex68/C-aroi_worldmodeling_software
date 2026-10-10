"""Owned-controller interruption fixture entry point, not a production runner."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from world_model.completion import StageContract
from world_model.safe_io import load_json
from world_model.supervisor import JobLimits, run_stage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    plan = load_json(args.plan)

    def gates(artifacts):
        qa = load_json(artifacts / "qa.json")
        return {"fixture_correct": {"passed": qa["passed"], "evidence": "qa.json"}}

    worker = Path(__file__).with_name("checkpoint_worker_v1.py")
    result = run_stage([sys.executable, "-B", str(worker), "--root", str(args.root), "--input", plan["input"], "--mode", plan["mode"]],
                       args.root, StageContract.from_dict(plan["contract"]), bindings=plan["bindings"],
                       dependency_roots={k: Path(v) for k, v in plan["roots"].items()},
                       limits=JobLimits(**plan["limits"]), gate_reader=gates)
    return 0 if result.get("completion", {}).get("may_advance") else 1


if __name__ == "__main__":
    raise SystemExit(main())
