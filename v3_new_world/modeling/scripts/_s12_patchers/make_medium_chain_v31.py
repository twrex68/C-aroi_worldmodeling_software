"""Bind the measured lone-height review exception in the held runner.

REUSE CHECK: v30 owns the single review Stage D branch, verified source,
owner, signatures and completion hold. Stage D v59 owns the exception gate.
This same-line patch changes only the review producer/contract selection.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "c1_s12_medium_chain_v30.py"
TARGET = HERE / "c1_s12_medium_chain_v31.py"
EXPECTED = "966cf60172f562f33a86bd23660cca15c4762f88b34368e39671c50e99757cf4"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: runner v30 exception anchor changed: " + old[:90])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v30 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body,
                '"""c1_s12_medium_chain_v30.py — opt-in Stage D review candidate.',
                '"""c1_s12_medium_chain_v31.py — exact-anomaly Stage D review candidate.\n'
                'REUSE CHECK: v30 owns the one held runner and review branch;\n'
                'v59 owns the author-directed count/height exception.\n\n'
                'c1_s12_medium_chain_v30.py — opt-in Stage D review candidate.')
    body = once(body,
                'if cmd[0] not in ("l3_mountain_lem_v44.py", "l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py") or os.environ.get("CEAROI_PROJECT"):',
                'if cmd[0] not in ("l3_mountain_lem_v44.py", "l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py") or os.environ.get("CEAROI_PROJECT"):')
    body = once(body,
                '    review_driver = cmd[0] == "l3_mountain_lem_v56.py"\n'
                '    native_driver = cmd[0] in ("l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py")\n'
                '    contract_path = HERE / ("s13_stage_d_input_contract_v3.json" if review_driver else\n'
                '                            "s13_stage_d_input_contract_v2.json" if native_driver else\n'
                '                            "s13_stage_d_input_contract_v1.json")',
                '    review_driver = cmd[0] in ("l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py")\n'
                '    exception_driver = cmd[0] == "l3_mountain_lem_v59.py"\n'
                '    native_driver = cmd[0] in ("l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py")\n'
                '    contract_path = HERE / ("s13_stage_d_input_contract_v4.json" if exception_driver else\n'
                '                            "s13_stage_d_input_contract_v3.json" if review_driver else\n'
                '                            "s13_stage_d_input_contract_v2.json" if native_driver else\n'
                '                            "s13_stage_d_input_contract_v1.json")')
    body = once(body,
                '    if review_driver and "--lone-cone-local-ceiling" not in cmd:\n'
                '        raise SystemExit("HOLD: review Stage D lacks approved local-ceiling option")',
                '    if review_driver and "--lone-cone-local-ceiling" not in cmd:\n'
                '        raise SystemExit("HOLD: review Stage D lacks approved local-ceiling option")\n'
                '    if exception_driver and _one_flag(cmd, "--lone-ceiling-review-exception", True) != contract.get("review_exception_limit"):\n'
                '        raise SystemExit("HOLD: measured review exception differs from contract")')
    body = once(body,
                '    driver_name = ("l3_mountain_lem_v56.py" if a.allow_native_review_stage_d else',
                '    driver_name = ("l3_mountain_lem_v59.py" if a.allow_native_review_stage_d else')
    body = once(body,
                '        d_args += ["--lone-cone-local-ceiling"]',
                '        review_contract = json.loads((HERE / "s13_stage_d_input_contract_v4.json").read_text(encoding="utf-8"))\n'
                '        d_args += ["--lone-cone-local-ceiling", "--lone-ceiling-review-exception",\n'
                '                   review_contract["review_exception_limit"]]')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v31 exists with different content")
    else:
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
