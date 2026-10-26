"""Select the measured lone roughness budget in the held review runner.

REUSE CHECK: v31 owns the one verified-source review branch, signature
contract, resource owner and restart. This parent-pinned patch changes only
its review driver/flag/contract selection; ordinary branches remain held.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "c1_s12_medium_chain_v31.py"
TARGET = HERE / "c1_s12_medium_chain_v32.py"
EXPECTED = "1b38451ef5af05023e60e199f92fcea7b48e33013f1d78b2ade5bbba7ecd3917"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: runner v31 budget anchor changed: " + old[:90])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v31 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body,
                '"""c1_s12_medium_chain_v31.py — exact-anomaly Stage D review candidate.',
                '"""c1_s12_medium_chain_v32.py — repaired lone-height Stage D review candidate.\n'
                'REUSE CHECK: v31 owns the held verified-source runner; v32\n'
                'binds only the author-directed v60 height-budget option.\n\n'
                'c1_s12_medium_chain_v31.py — exact-anomaly Stage D review candidate.')
    body = once(body,
                '"l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py") or os.environ.get("CEAROI_PROJECT"):',
                '"l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py", "l3_mountain_lem_v60.py") or os.environ.get("CEAROI_PROJECT"):')
    body = once(body,
                '    review_driver = cmd[0] in ("l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py")\n'
                '    exception_driver = cmd[0] == "l3_mountain_lem_v59.py"\n'
                '    native_driver = cmd[0] in ("l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py")\n'
                '    contract_path = HERE / ("s13_stage_d_input_contract_v4.json" if exception_driver else',
                '    review_driver = cmd[0] in ("l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py", "l3_mountain_lem_v60.py")\n'
                '    exception_driver = cmd[0] == "l3_mountain_lem_v59.py"\n'
                '    budget_driver = cmd[0] == "l3_mountain_lem_v60.py"\n'
                '    native_driver = cmd[0] in ("l3_mountain_lem_v45.py", "l3_mountain_lem_v56.py", "l3_mountain_lem_v59.py", "l3_mountain_lem_v60.py")\n'
                '    contract_path = HERE / ("s13_stage_d_input_contract_v5.json" if budget_driver else\n'
                '                            "s13_stage_d_input_contract_v4.json" if exception_driver else')
    body = once(body,
                '    if exception_driver and _one_flag(cmd, "--lone-ceiling-review-exception", True) != contract.get("review_exception_limit"):\n'
                '        raise SystemExit("HOLD: measured review exception differs from contract")',
                '    if exception_driver and _one_flag(cmd, "--lone-ceiling-review-exception", True) != contract.get("review_exception_limit"):\n'
                '        raise SystemExit("HOLD: measured review exception differs from contract")\n'
                '    if budget_driver and (any(flag not in cmd for flag in contract["required_review_flags"])\n'
                '                          or any(flag in cmd for flag in contract["forbidden_review_flags"])):\n'
                '        raise SystemExit("HOLD: repaired lone-height flags differ from review contract")')
    body = once(body,
                '    driver_name = ("l3_mountain_lem_v59.py" if a.allow_native_review_stage_d else',
                '    driver_name = ("l3_mountain_lem_v60.py" if a.allow_native_review_stage_d else')
    body = once(body,
                '        review_contract = json.loads((HERE / "s13_stage_d_input_contract_v4.json").read_text(encoding="utf-8"))\n'
                '        d_args += ["--lone-cone-local-ceiling", "--lone-ceiling-review-exception",\n'
                '                   review_contract["review_exception_limit"]]',
                '        d_args += ["--lone-cone-local-ceiling", "--lone-roughness-budget"]')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: v32 exists with different content")
    if not TARGET.exists():
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
