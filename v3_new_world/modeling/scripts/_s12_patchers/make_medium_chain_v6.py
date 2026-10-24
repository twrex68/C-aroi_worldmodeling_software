"""Next-version fail-closed input/completion repair of the installed medium chain.

REUSE CHECK (18 October 2026): searched code inventory, generation registry,
production scripts and LP reuse handoff by runner, input selection and scientific
gate method. Closest assets are medium chain v5 (extended here), s13_complete_v2
(exact completion), and c1_tracked_run_v2 (provenance). The old world_model
supervisor is contract evidence but must not become a second pipeline. This
patch does not change any terrain producer or make an LP run available.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v5.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v6.py"
EXPECTED = "7314e944a4d17074d11621d4434893792ad1faecd176b7caa8ab5b5f25441cc9"
PREVIOUS_TARGET = "a2ea546766c89d8fad9db08bb0a3461c4f475bd68d8ec232de322e9fd43f4c35"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: v5 anchor count {text.count(old)} for {old[:70]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v5 parent differs from pinned source")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text,
        '"""c1_s12_medium_chain_v5.py — fail-closed hold repair of v4.',
        '"""c1_s12_medium_chain_v6.py — exact first-stage source closure of held v5.\n\nREUSE CHECK: _s12_patchers/make_medium_chain_v6.py and\nChatGPT/world_model/LP_REUSE_CHECK_2026-10-18.md. The same installed\nparameterized chain is extended; no parallel runner or producer is added.')
    text = replace_once(text, 'import argparse, hashlib, json, subprocess, sys, time',
        'import argparse, ast, hashlib, importlib.metadata, json, os, subprocess, sys, time')
    text = replace_once(text, 'import s13_complete_v1 as COMPLETE',
        'import s13_complete_v2 as COMPLETE')
    text = replace_once(text,
        'RUN_ENABLED = False  # implicit producer reads are not yet fully bound; see LP reuse check',
        'RUN_ENABLED = False  # only first-stage closure is audited; committed producer work remains held')
    text = replace_once(text,
        'def _signatures(cmd, needs):\n    """Bind the declared command, CLI path inputs, predecessor records and static code closure."""',
        '''def _signatures(name, slug, part, cmd, needs):
    """Bind exact first-stage inputs; refuse any stage without a checked closure."""
    if name != "fjord_regions":
        raise SystemExit(f"HOLD: {name} has no source-checked implicit-input contract")
    if "--districts" not in cmd or "--zone" in cmd or "--extend" in cmd:
        raise SystemExit("HOLD: fjord source branch differs from audited districts branch")''')
    text = replace_once(text,
        '''    producer = (HERE / cmd[0]).resolve()
    code =''',
        '''    if os.environ.get("CEAROI_PROJECT"):
        raise SystemExit("HOLD: CEAROI_PROJECT changes the producer's internal data root")
    producer = (HERE / cmd[0]).resolve()
    tree = ast.parse(producer.read_text(encoding="utf-8"))
    part_nodes = [node.value for node in tree.body if isinstance(node, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == "PARTS" for t in node.targets)]
    if len(part_nodes) != 1:
        raise SystemExit("HOLD: fjord producer partition selector is not uniquely auditable")
    selected_part = ast.literal_eval(part_nodes[0]).get(slug, f"partition_20260924_v17d_{slug}")
    if selected_part != part:
        raise SystemExit(f"HOLD: stage config partition {part} differs from producer choice {selected_part}")
    code =''')
    text = replace_once(text,
        '''    code = {PV.rel(p): PV.sha256(p) for p in [producer, *PV.local_imports(producer)]}
    inputs = {"command": _digest(cmd), "stage_args": PV.sha256(HERE / "s12_medium_stage_args_v1.json")}
    paths = list(needs)''',
        '''    code_files = [producer, *PV.local_imports(producer), Path(__file__),
                  Path(COMPLETE.__file__), HERE / "c1_tracked_run_v2.py",
                  HERE / "cearoi_provenance_v1.py"]
    code = {PV.rel(p): PV.sha256(p) for p in code_files}
    versions = {pkg: importlib.metadata.version(pkg)
                for pkg in ("numpy", "scipy", "numba", "Pillow")}
    runtime = {"executable": str(Path(sys.executable).resolve()),
               "executable_sha256": PV.sha256(Path(sys.executable)),
               "python": sys.version, "packages": versions}
    inputs = {"command": _digest(cmd),
              "stage_args": PV.sha256(HERE / "s12_medium_stage_args_v1.json"),
              "runtime": _digest(runtime)}
    paths = list(needs)
    paths.extend((f"{RF}/{part}/{slug}_partition.npz",
                  f"{RF}/c1/refit_drymatched_20260918/{slug}/candidate_transform.json"))''')
    text = replace_once(text,
        'inputs, code = _signatures(cmd, needs)',
        'inputs, code = _signatures(name, s, part, cmd, needs)')
    text = replace_once(text,
        '''            dependency_bundle={"scope": "declared CLI inputs and static local code closure"},''',
        '''            dependency_bundle={"scope": "fjord-regions districts branch plus exact native partition, transform, runtime and code closure",
                               "closed_stage": "fjord_regions"},''')
    text = replace_once(text,
        '''        ok, reasons = COMPLETE.stage_reusable(out_dir, inputs, code)
        if not ok:
            raise SystemExit(f"STOPPED at {name}: completion readback failed: {reasons}")''',
        '''        ok, reasons = COMPLETE.validate_complete(out_dir, inputs, code)
        if not ok:
            raise SystemExit(f"STOPPED at {name}: structural completion readback failed: {reasons}")
        raise SystemExit(f"HOLD after {name}: independent scientific gate and acceptance record pending")''')
    text = replace_once(text,
        '== MEDIUM {s} {G} STRUCTURAL OUTPUTS COMPLETE; scientific and author gates pending',
        '== MEDIUM {s} {G} HELD; every stage requires independent science gates')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") == text:
            pass
        elif sha256(TARGET.read_bytes()).hexdigest() == PREVIOUS_TARGET:
            TARGET.write_text(text, encoding="utf-8")
        else:
            raise SystemExit("REFUSED: v6 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8")
    print(f"v6 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
