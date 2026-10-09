"""agent_G (coordinator request iii): WHICH TILES would v29 re-roll on Kethara's full sheet -- without running any tile.
Runs the scratch v29 driver with the rollout's exact Stage D arguments (+ the G5 set) against a COPY of the rollout's work
folder; at the driver's own 'tiles to run' line (after the todo list is built from the checkpoints and sig_of), a print hook
reads main()'s frame, lists every tile (its bbox, own cells, own fjord cells, the stored checkpoint signature vs v29's, the
status) and stops the process (SystemExit) before any tile job is submitted. Nothing is written except the listing JSON."""
import builtins
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts"))
sys.path.insert(0, str(HERE / "v29"))
import l3_mountain_lem_v29 as D  # noqa: E402

D.PROJECT = MOD.parents[1]
D.RF = MOD / "intermediates" / "rf1"
D.ANCH = D.RF / "dem_anchors_20260924_v1" / "anchors.json"
OUT = HERE / "dry_tiles_v29_kethara.json"
_print = builtins.print


def hook(*args, **kw):
    msg = " ".join(str(a_) for a_ in args)
    if msg.startswith("tiles to run"):
        f = sys._getframe(1)
        L = f.f_locals
        tiles, sig_of, todo, tog, lab, upl, dom, work, sig = (L[k] for k in ("tiles", "sig_of", "todo", "tog", "lab", "upl", "dom", "work", "sig"))
        fjd_aff, fjd_sig, fjd_rep = L.get("fjd_aff"), L.get("fjd_sig"), L.get("fjd_rep")
        rows = []
        for ti, tl in enumerate(tiles):
            y0, y1, x0, x1 = tl["bbox"]
            sl = (slice(y0, y1), slice(x0, x1))
            own = (tog[lab[sl]] == ti) & (lab[sl] > 0)
            s29 = sig_of(ti)
            s27 = s29[:-len(fjd_sig)] if fjd_sig and s29.endswith(fjd_sig) else s29
            ck = Path(work) / f"tile_{ti:04d}.npz"
            part = Path(work) / f"tile_{ti:04d}_part.npz"
            stored = None; bbox_ok = None
            if ck.exists():
                d_ = np.load(ck)
                stored = json.loads(str(d_["meta"])).get("sig"); bbox_ok = tuple(int(v) for v in d_["bbox"]) == (y0, y1, x0, x1)
            elif part.exists():
                stored = "(part checkpoint only: " + str(np.load(part)["sig"]) + ")"
            status = ("resume" if (stored == s29 and bbox_ok) else ("re-roll (v29 signature differs)" if ck.exists() else "re-roll (no finished checkpoint in the copy)"))
            rows.append(dict(tile=ti, bbox=[y0, y1, x0, x1], groups=len(tl["groups"]), own_px=int(own.sum()), own_fjord_px=int((own & (upl[sl] == 1)).sum()),
                             bbox_fjord_affected_px=int(fjd_aff[sl].sum()) if fjd_aff is not None else 0, carries_fd29=bool(fjd_sig and s29.endswith(fjd_sig)),
                             stored_equals_v27_sig=(stored == s27) if ck.exists() else None, in_todo=ti in todo, status=status))
        rr = [r_ for r_ in rows if r_["status"] != "resume"]
        res = dict(note=__doc__, base_sig=sig, fd29_suffix=fjd_sig, tiles=len(tiles), todo=len(todo), driver_line=msg,
                   resume=dict(n=sum(1 for r_ in rows if r_["status"] == "resume"), own_px=sum(r_["own_px"] for r_ in rows if r_["status"] == "resume"),
                               own_fjord_px=sum(r_["own_fjord_px"] for r_ in rows if r_["status"] == "resume")),
                   reroll=dict(n=len(rr), own_px=sum(r_["own_px"] for r_ in rr), own_fjord_px=sum(r_["own_fjord_px"] for r_ in rr),
                               because_fd29=[r_["tile"] for r_ in rr if r_["carries_fd29"]], because_no_checkpoint=[r_["tile"] for r_ in rr if not r_["carries_fd29"]]),
                   stored_sigs_match_v27_base=sum(1 for r_ in rows if r_["stored_equals_v27_sig"]), stored_checkpoints=sum(1 for r_ in rows if r_["stored_equals_v27_sig"] is not None),
                   fjord_detail=({k_: v_ for k_, v_ in fjd_rep.items() if k_ in ("px", "fjord_time_v29", "signature")} if fjd_rep else None), rows=rows)
        OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
        _print(msg)
        _print("DRY LISTING written:", OUT, {k_: res[k_] for k_ in ("tiles", "todo", "resume", "reroll", "stored_sigs_match_v27_base", "stored_checkpoints")})
        raise SystemExit(0)
    _print(*args, **kw)


builtins.print = hook
if __name__ == "__main__":
    sys.argv[0] = str(HERE / "v29" / "l3_mountain_lem_v29.py")
    D.main()
