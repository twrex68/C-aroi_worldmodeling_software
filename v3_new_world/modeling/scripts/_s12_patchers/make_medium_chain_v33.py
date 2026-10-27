"""Bind the verified v61 Stage D driver in the single held review runner.

REUSE CHECK: c1_s12_medium_chain_v32.py owns the review branch, source
receipt, owner limits and restart; v5 owns the audited input contract.
This parent-pinned patch changes their driver binding only.
"""
import ast
import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RUNNER_SRC = HERE / "c1_s12_medium_chain_v32.py"
RUNNER_DST = HERE / "c1_s12_medium_chain_v33.py"
CONTRACT_SRC = HERE / "s13_stage_d_input_contract_v5.json"
CONTRACT_DST = HERE / "s13_stage_d_input_contract_v6.json"
RUNNER_SHA = "54544722b6fe50900ce37fa10db65833ef987419eed5efdb0d9a223a3562d9ef"
CONTRACT_SHA = "3d91154e7f3c77a2151ea7f7b5381cf8418bd2fdfe158b5ab1497729f23c1bf2"
DRIVER_SHA = "a87fe92a64aed3252aa8fa616d25a65a7d9b4755816f25de5af539c9f1c9fa13"


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise SystemExit(f"REFUSED: parent hash changed: {path.name}")
    return raw.decode("utf-8").replace("\r\n", "\n")


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: binding anchor count changed: {old[:80]}")
    return body.replace(old, new, 1)


def create(path, body):
    if path.exists():
        if path.read_text(encoding="utf-8") != body:
            raise SystemExit(f"REFUSED: existing version differs: {path.name}")
        return
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(body)
        stream.flush()


def main():
    runner = checked(RUNNER_SRC, RUNNER_SHA)
    runner = once(runner,
        '"""c1_s12_medium_chain_v32.py — repaired lone-height Stage D review candidate.',
        '"""c1_s12_medium_chain_v33.py — v61 Stage D review candidate.\n'
        'REUSE CHECK: v32 owns the held runner; v33 binds only v61 and contract v6.\n\n'
        'c1_s12_medium_chain_v32.py — repaired lone-height Stage D review candidate.')
    old_driver = '"l3_mountain_lem_v60.py"'
    if runner.count(old_driver) != 5:
        raise SystemExit("REFUSED: v60 runner anchors changed")
    runner = runner.replace(old_driver, '"l3_mountain_lem_v61.py"')
    runner = once(runner, '"s13_stage_d_input_contract_v5.json"',
                  '"s13_stage_d_input_contract_v6.json"')
    ast.parse(runner, filename=str(RUNNER_DST))

    contract = checked(CONTRACT_SRC, CONTRACT_SHA)
    contract = once(contract, '"cearoi_s13_stage_d_input_contract_v5"',
                    '"cearoi_s13_stage_d_input_contract_v6"')
    contract = once(contract, '"l3_mountain_lem_v60.py"',
                    '"l3_mountain_lem_v61.py"')
    contract = once(contract,
                    '"00cdd9fe52ad6f14881aec4908ac51076149023fc9498368a89f9c644b8d172a"',
                    '"' + DRIVER_SHA + '"')
    json.loads(contract)
    create(RUNNER_DST, runner)
    create(CONTRACT_DST, contract)
    print(RUNNER_DST.name, sha256(RUNNER_DST.read_bytes()).hexdigest())
    print(CONTRACT_DST.name, sha256(CONTRACT_DST.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
