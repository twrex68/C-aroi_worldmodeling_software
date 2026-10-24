"""Select the recoverable native Stage C candidate in the held runner.

REUSE CHECK: searched code_inventory.csv and installed medium-chain v20-v21.
v21 already owns source signatures, commands and the hard launch hold. Update
only its native Stage C selector to v28; retain the default C26/D44 path and
the D45 candidate selection. See CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v21.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v22.py"
EXPECTED = "f7587ae3aa7449417254048ab22f996d2eafa641ece2ae2662c42e669f6a2c6a"


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v21 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = "l3_uplift_field_v27.py"
    if body.count(old) != 3:
        raise SystemExit("REFUSED: unexpected native Stage C selector count")
    body = body.replace(old, "l3_uplift_field_v28.py")
    body = body.replace("Stage C v27: exact verified native source import",
                        "Stage C v28: exact verified native source import with retained-source restart")
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v22 exists with different content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("runner v22 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
