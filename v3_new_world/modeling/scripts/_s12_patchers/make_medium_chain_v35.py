"""Opt-in bed-derivative binding in the installed review runner.
REUSE CHECK: v34 supplies tracking, ownership, recovery and held downstream
stages; input contract v7 binds independently verified source derivatives.
No terrain equations or default command paths change. Source specifics are
contract data. This parent-pinned patcher regenerates the next runner version.
"""
import ast
import hashlib
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
PARENT=HERE/'c1_s12_medium_chain_v34.py'
TARGET=HERE/'c1_s12_medium_chain_v35.py'
PARENT_SHA='0279fc4da3c9307a6f96ec1d9d9236c18be90e001eee1a0097143f3195e73bd5'

def once(body,old,new):
    if body.count(old)!=1:raise RuntimeError(f'Anchor count differs: {old[:80]}')
    return body.replace(old,new,1)

def main():
    raw=PARENT.read_bytes();assert hashlib.sha256(raw).hexdigest()==PARENT_SHA
    body=raw.decode('utf-8').replace('\r\n','\n')
    body=once(body,'"""c1_s12_medium_chain_v34.py',
        '"""c1_s12_medium_chain_v35.py — opt-in verified bed derivative review.\n'
        'REUSE CHECK: v34 owns the runner/recovery; v7 binds the verified derivative.\n'
        'All default scientific commands remain unchanged; downstream stays held.\n\n'
        'c1_s12_medium_chain_v34.py')
    body=once(body,'def _verified_review_source(evidence_raw, field, slug):',
        'def _verified_review_source(evidence_raw, field, slug, bed_completion=False):')
    body=once(body,'    proof = json.loads(receipt.read_text(encoding="utf-8"))\n    if (proof.get("schema")',
        '''    proof = json.loads(receipt.read_text(encoding="utf-8"))
    if bed_completion:
        cfg = json.loads((HERE / "s13_stage_d_input_contract_v7.json").read_text(encoding="utf-8"))
        binding = cfg.get("verified_derivative_sources", {}).get(slug)
        if not binding or cfg.get("status") != "REVIEW_CANDIDATE":
            raise SystemExit("HOLD: no verified derivative binding for selected sheet")
        if (receipt != (PV.PROJECT / binding["receipt"]).resolve()
                or field != (PV.PROJECT / binding["generation"]).resolve()
                or proof.get("schema") != "native-source-bed-derivative-readback-v1"
                or proof.get("passed") is not True or proof.get("terrain_complete") is not False
                or proof.get("generation") != field.name
                or proof.get("held_water_bank_changes") != 0 or proof.get("range_changes") != 0):
            raise SystemExit("HOLD: derivative source receipt does not bind exact pending field")
        for relative, expected in binding["artifacts"].items():
            member = (PV.PROJECT / relative).resolve()
            if (not member.is_relative_to(PV.PROJECT) or not member.is_file()
                    or PV.sha256(member) != expected):
                raise SystemExit(f"HOLD: verified derivative artifact changed: {relative}")
        if proof.get("npz_sha256") != PV.sha256(field / f"{slug}_uplift_field.npz"):
            raise SystemExit("HOLD: derivative field differs from independent readback")
        return PV.sha256(receipt)
    if (proof.get("schema")''')
    body=once(body,'a.native_source_evidence, (HERE / FLD).resolve(), s)',
        'a.native_source_evidence, (HERE / FLD).resolve(), s, a.bed_completion_review)')
    body=once(body,'                (HERE / FLD).resolve(), s)',
        '                (HERE / FLD).resolve(), s, a.bed_completion_review)')
    # Only driver-membership selectors gain v62; the default selection is intact.
    for prefix in ('    if cmd[0] not in (','    review_driver = cmd[0] in (','    native_driver = cmd[0] in ('):
        lines=body.splitlines(keepends=True);found=[i for i,l in enumerate(lines) if l.startswith(prefix) and 'l3_mountain_lem_v61.py' in l];assert len(found)==1
        i=found[0];lines[i]=lines[i].replace('"l3_mountain_lem_v61.py")','"l3_mountain_lem_v61.py", "l3_mountain_lem_v62.py")');body=''.join(lines)
    body=once(body,'    budget_driver = cmd[0] == "l3_mountain_lem_v61.py"',
        '    budget_driver = cmd[0] in ("l3_mountain_lem_v61.py", "l3_mountain_lem_v62.py")')
    body=once(body,'contract_path = HERE / ("s13_stage_d_input_contract_v6.json" if budget_driver else',
        'contract_path = HERE / ("s13_stage_d_input_contract_v7.json" if cmd[0] == "l3_mountain_lem_v62.py" else\n'
        '                            "s13_stage_d_input_contract_v6.json" if budget_driver else')
    body=once(body,'    a = ap.parse_args()',
        '    ap.add_argument("--bed-completion-review", action="store_true", help="select the independently bound bed derivative and counter-ramp; review only")\n'
        '    a = ap.parse_args()\n'
        '    if a.bed_completion_review and not a.allow_native_review_stage_d:\n'
        '        raise SystemExit("HOLD: bed derivative requires the held native review branch")')
    body=once(body,'        FLD = str((PV.PROJECT / selected.get("generation", "")).resolve())',
        '        source_root = (HERE / RF).resolve() if a.bed_completion_review else PV.PROJECT\n'
        '        FLD = str((source_root / selected.get("generation", "")).resolve())')
    body=once(body,'    driver_name = ("l3_mountain_lem_v61.py" if a.allow_native_review_stage_d else',
        '    driver_name = ("l3_mountain_lem_v62.py" if a.bed_completion_review else\n'
        '                   "l3_mountain_lem_v61.py" if a.allow_native_review_stage_d else')
    body=once(body,'    step("stageD", LEM,',
        '    if a.bed_completion_review:\n'
        '        d_args += ["--pass-counter-ramp"]\n'
        '    step("stageD", LEM,')
    body=once(body,'                    "--authority", AUTH, "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]',
        '                    "--authority", ("R151; bed-derivative review" if a.bed_completion_review else AUTH), "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]')
    ast.parse(body)
    if TARGET.exists():assert TARGET.read_text(encoding='utf-8')==body
    else:
        with TARGET.open('x',encoding='utf-8',newline='\n') as f:f.write(body);f.flush()
    print(TARGET.name,hashlib.sha256(TARGET.read_bytes()).hexdigest())

if __name__=='__main__':main()
