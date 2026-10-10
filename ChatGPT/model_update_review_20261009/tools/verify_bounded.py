"""Bounded review probes; no production model run, no inherited data overwrite."""
from pathlib import Path
import contextlib
import importlib.util
import io
import json
import tempfile
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "v3_new_world/modeling/scripts"
OUT = ROOT / "ChatGPT/model_update_review_20261009/evidence"
sys.path.insert(0, str(SCRIPTS))

def module(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

t0 = time.perf_counter()
results = {}
log = io.StringIO()
with contextlib.redirect_stdout(log):
    metric = module("test_cearoi_metric_v1")
    metric_cases = {}
    for name in sorted(vars(metric)):
        fn = getattr(metric, name)
        if name.startswith("t") and callable(fn):
            try:
                fn()
                metric_cases[name] = "pass"
            except Exception as exc:
                metric_cases[name] = f"{type(exc).__name__}: {exc}"
    results["existing_metric_fixtures"] = metric_cases
    completion = module("test_s13_complete_v1")
    with tempfile.TemporaryDirectory(prefix="completion_review_") as scratch:
        completion.SCRATCH = Path(scratch) / "cases"
        completion.main()
        results["existing_completion_cases"] = [{"case": x[0], "passed": x[2]} for x in completion.RESULTS]
        import s13_complete_v1 as sc
        bad = Path(scratch) / "malformed"
        bad.mkdir()
        probes = {
            "status_only": {"status": "COMPLETE"},
            "wrong_schema": {"status": "COMPLETE", "schema": "unrecognized"},
            "non_boolean_gate": {"status": "COMPLETE", "gates": {"required": "FAIL"}},
            "wrong_gate_type": {"status": "COMPLETE", "gates": [False]},
        }
        results["completion_adversarial_probes"] = {}
        for label, record in probes.items():
            (bad / "COMPLETE.json").write_text(json.dumps(record), encoding="utf-8")
            try:
                ok, reasons = sc.stage_reusable(bad, {}, {})
                results["completion_adversarial_probes"][label] = {"accepted": ok, "reasons": reasons}
            except Exception as exc:
                results["completion_adversarial_probes"][label] = {"exception": type(exc).__name__, "message": str(exc)}
    erosion = module("test_cearoi_erosion_v6")
    er_cases = {}
    for name in ("f7", "f1", "f2", "f3_f4", "f5", "f6"):
        try:
            getattr(erosion, name)()
            er_cases[name] = "pass"
        except Exception as exc:
            er_cases[name] = f"{type(exc).__name__}: {exc}"
    results["existing_erosion_v6_fixtures"] = er_cases
results["elapsed_seconds"] = time.perf_counter() - t0
results["scope"] = "small numerical/metadata fixtures; no full sheet or climate release run; E7 D-infinity not certified"
(OUT / "bounded_checks.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
(OUT / "bounded_checks.log").write_text(log.getvalue(), encoding="utf-8")
print(json.dumps(results, indent=2))
