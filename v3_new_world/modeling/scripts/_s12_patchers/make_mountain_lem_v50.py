"""Make the pinned Stage D producer publish its checkpoints and outputs durably.

REUSE CHECK: searched the code inventory, Stage D v49, source-support v13's
fsynced same-volume publication, and the existing provenance writer. Stage D
v49 already owns these checkpoint and result files. Extend that same producer
line; no alternate runner, terrain equation, input field or acceptance rule.
"""

import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v49.py"
TARGET = HERE / "l3_mountain_lem_v50.py"
EXPECTED = "a906b4cfcb73838b51524e3cce28caf141dd834195b9495fad28842b5229061b"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v49 patch point: " + old[:80])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: driver v49 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "import os\nimport time\n", "import os\nimport tempfile\nimport time\n")
    body = replace_once(body,
'''def _savez_atomic(path, **kw):
    ''' + "'''v11: write to a temporary name, then rename (a crash cannot leave a half-written checkpoint).'''" + '''
    tmp = path.with_name(path.stem + '_tmp.npz')
    np.savez(tmp, **kw)
    os.replace(tmp, path)
''',
'''def _publish_durable_v50(path, writer):
    """Publish one saved artifact after same-volume flush, fsync and readback.

    A crash leaves the uniquely named .part file for diagnosis. A fresh run
    does not mistake that partial for a checkpoint or completed result.
    """
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode="w+b", dir=path.parent,
                                     prefix=path.name + ".", suffix=".part", delete=False) as stream:
        temporary = Path(stream.name)
        writer(stream)
        stream.flush()
        os.fsync(stream.fileno())
    with temporary.open("rb") as stream:
        if not stream.read(1):
            raise SystemExit(f"REFUSED v50: empty saved artifact {temporary}")
    os.replace(temporary, path)


def _savez_atomic(path, **kw):
    """The existing Stage D checkpoint format with durable publication."""
    _publish_durable_v50(path, lambda stream: np.savez(stream, **kw))
''')
    body = replace_once(body,
'''    out.mkdir(parents=True)
    np.save(out / f"{slug}_lem.npy", z)
    np.save(out / f"{slug}_lem_domain.npy", dom)
    np.save(out / f"{slug}_lem_start.npy", zs)          # v12: the (pre-carve) start
    np.save(out / f"{slug}_lem_raw.npy", z_raw)         # v12: the landscape model before the rescales and fits
    if ps_routes is not None:                          # v19: the pass frame and the proven routes (for the measure plates)
        (out / 'pass_routes_v19.json').write_text(json.dumps(ps_routes), encoding='utf-8')
        if ps_rel is not None:
            np.savez_compressed(out / 'pass_frame_v19.npz', released=ps_rel, crest=ps_crest)
    if ps_ramp is not None:                            # v24: the graded approach's fill (m; 0 where nothing was raised)
        np.savez_compressed(out / 'pass_ramp_v24.npz', fill=ps_ramp)
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")''',
'''    out.mkdir(parents=True)
    _publish_durable_v50(out / f"{slug}_lem.npy", lambda stream: np.save(stream, z, allow_pickle=False))
    _publish_durable_v50(out / f"{slug}_lem_domain.npy", lambda stream: np.save(stream, dom, allow_pickle=False))
    _publish_durable_v50(out / f"{slug}_lem_start.npy", lambda stream: np.save(stream, zs, allow_pickle=False))
    _publish_durable_v50(out / f"{slug}_lem_raw.npy", lambda stream: np.save(stream, z_raw, allow_pickle=False))
    if ps_routes is not None:
        _publish_durable_v50(out / 'pass_routes_v19.json', lambda stream: stream.write(json.dumps(ps_routes).encode('utf-8')))
        if ps_rel is not None:
            _publish_durable_v50(out / 'pass_frame_v19.npz',
                                 lambda stream: np.savez_compressed(stream, released=ps_rel, crest=ps_crest))
    if ps_ramp is not None:
        _publish_durable_v50(out / 'pass_ramp_v24.npz',
                             lambda stream: np.savez_compressed(stream, fill=ps_ramp))''')
    body = replace_once(body,
'''    cv.save(out / f"{slug}_lem_sheet_plate.png")
    print(json.dumps({k: report[k] for k in ("domain_px",''',
'''    _publish_durable_v50(out / f"{slug}_lem_sheet_plate.png", lambda stream: cv.save(stream, format="PNG"))
    # Publish the report last; a directory with incomplete member files cannot
    # be mistaken for a reported Stage D result. Independent gates still decide acceptance.
    _publish_durable_v50(out / "report.json", lambda stream: stream.write(json.dumps(report, indent=1).encode('utf-8')))
    print(json.dumps({k: report[k] for k in ("domain_px",''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v50 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: driver v50 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: driver v50 final readback")
    print("driver v50 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
