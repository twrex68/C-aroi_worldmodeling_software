import json
from pathlib import Path
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")

print("=== norway_branching_stats.json ===")
print(json.dumps(json.loads((RET/"code"/"norway_branching_stats.json").read_text(encoding="utf-8")), indent=1))

print("\n=== yellow_squares_raw.json ===")
print(json.dumps(json.loads((RET/"code"/"yellow_squares_raw.json").read_text(encoding="utf-8")), indent=1))
