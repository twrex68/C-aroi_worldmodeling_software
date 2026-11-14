"""Allocate the prepared analytical measurement within the existing balance."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
ctl=json.loads((D/'CONTROL.json').read_text(encoding='utf-8-sig'))
assert ctl['reservation_owned_seconds']==10 and ctl['starting_owned_seconds']==132.68
assert len(ctl['jobs'])==1
plan=json.loads((D/'NEXT_STEP.json').read_text(encoding='utf-8'))
assert plan['reserved_existing_seconds']==20 and not plan['production_changes']
ctl.update(reservation_owned_seconds=30,reservation_output_bytes=20000000,
    scope_extension='Execute the prepared unchanged-kernel analytical scale measurement within existing author resources; no added credit, terrain, layout, acquisition or production edit.')
(D/'CONTROL.json').write_text(json.dumps(ctl,indent=2)+'\n',encoding='utf-8')
