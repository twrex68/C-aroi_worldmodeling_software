"""Check the gate receipt before a new evidence owner creates any state."""
import json
import os
from pathlib import Path

from ..contracts import ContractError

HERE = Path(__file__).resolve().parent


def require_gate_record(project, report):
    evidence = HERE.parent / 'evidence'
    if not report.is_relative_to(evidence):
        evidence = project / 'ChatGPT/world_model/evidence'
    round_dir = report.parent.relative_to(evidence)
    closed = json.loads((HERE / 'ROUNDS_BEFORE_GATE.json').read_bytes())
    if any(Path(name).parent.relative_to('ChatGPT/world_model/evidence') == round_dir
           for name in closed['launchers']):
        return
    record = report.with_name(report.name + '.obligations.json')
    try:
        receipt = json.loads(record.read_bytes())
    except (OSError, ValueError) as exc:
        raise ContractError(f"Readable obligations gate record required: {record}") from exc
    if not isinstance(receipt, dict) or receipt.get('allowed') is not True:
        raise ContractError(f"Affirmative obligations gate record required: {record}")
    active = os.environ.get('CEAROI_OBLIGATIONS_RECORD')
    if not active or Path(active).resolve() != record:
        raise ContractError(f"Launch through the obligations gate for this report: {record}")
