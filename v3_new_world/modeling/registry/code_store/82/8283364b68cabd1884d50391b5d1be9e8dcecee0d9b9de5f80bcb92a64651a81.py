#!/usr/bin/env python3
"""
make_mountain_lem_v37.py -- driver v37 = v36 + --tile-plan-splice (agent_M, 2026-10-01; R108-4: "every other island's treatment
frozen"): a re-rolled tile's GROUPS whose inputs did not change keep the reference checkpoint's heights. Every flag off == v36
bit-exact (the new code runs only under the flag).

Why. A tile holds one or more groups (make_tiles buckets the small ones). v35's plan re-rolls a whole tile when its inputs
changed, so the other groups in an island's tile are recomputed too. The engine couples the groups of one tile numerically
(the priority-flood heap is shared: the order among equal keys moves an epsilon fill, which a 300-step landscape model
amplifies; the diffusion substeps follow max(D) over the tile), so a recomputed unchanged group does not come back
bit-identical: on Kethara the re-run of tile 31 (KETHARA-ISL-040 + a 20,281-px group of body 3) changed 1,342 cells of
body 3, and the per-group fits then spread that change over the whole group. (Agent M NOTES.md, the Kethara test run.)

What v37 adds.
  --tile-plan-splice   with --tile-plan / --plan-only: each plan row gains 'groups' = {group id: {px, h}}, h = sha256 over the
                       GROUP's own dependency set (its own cells, the non-seed cells 8-connected to them, dilated by the tile's
                       r px) of the v35 inputs and dmf; with --tile-plan-ref: for every tile the plan re-rolls, the groups whose
                       h and px equal the reference row's are SPLICED: before the pool runs, the reference checkpoint
                       (tile_NNNN.npz under the reference signature) is kept as tile_NNNN_ref35.npz (REFUSED if it is not
                       there), and after the tiles are assembled those groups' own cells take its heights. The report's
                       tile_plan_v35 gains splice_v37 (the rule; per tile the spliced groups, their px and the largest change
                       the splice undid).
A spliced group's heights are the reference run's for exactly its inputs (its hash proves them equal); the island's group
is the new run's. The reference plan for a splice must be written by v37 (--plan-only --tile-plan-splice) so its rows carry
the group hashes.

    python make_mountain_lem_v37.py [--src scripts/l3_mountain_lem_v36.py] [--out scripts/l3_mountain_lem_v37.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
NL = chr(10)

HEAD_OLD = '"""' + NL + 'v36 (2026-10-01, agent_K; R107-10, Stage H):'
HEAD_NEW = ('"""' + NL + 'v37 (2026-10-01, agent_M; R108-4): --tile-plan-splice -- a re-rolled tile\'s groups whose own inputs equal the reference' + NL
            + 'plan\'s (a per-group hash over the group\'s dependency set) keep the reference checkpoint\'s heights (kept as tile_NNNN_ref35.npz),' + NL
            + 'so an island rebuilt in a bucket tile does not recompute its tile-mates. Every flag off == v36 bit-exact.' + NL
            + 'v36 (2026-10-01, agent_K; R107-10, Stage H):')

ARG_OLD = '    ap.add_argument("--plan-only", action="store_true", help="v35: write --tile-plan and stop before any tile runs (nothing under --out)")' + NL
ARG_NEW = (ARG_OLD
           + '    ap.add_argument("--tile-plan-splice", action="store_true", help="v37 (R108-4): per-group hashes in the plan; with --tile-plan-ref a re-rolled tile\'s groups whose hash equals the reference\'s keep the reference checkpoint\'s heights (off = v36)")' + NL)
CHK_OLD = ("    if a.tile_plan_strict and not a.tile_plan_ref:" + NL
           + '        raise SystemExit("REFUSED v35: --tile-plan-strict needs --tile-plan-ref")' + NL)
CHK_NEW = (CHK_OLD
           + "    if a.tile_plan_splice and not (a.tile_plan_ref or a.plan_only):" + NL
           + '        raise SystemExit("REFUSED v37: --tile-plan-splice needs --tile-plan-ref (or --plan-only with --tile-plan to write a reference plan with group hashes)")' + NL)

INIT_OLD = "    tp35_rep = None; in35 = [''] * len(tiles)" + NL
INIT_NEW = "    tp35_rep = None; in35 = [''] * len(tiles); splice37 = {}   # v37: re-rolled tile -> its spliced groups" + NL

ROW_OLD = ("            rows35.append(dict(tile=ti_, bbox=[y0_, y1_, x0_, x1_], own_px=int(own_.sum()), dep_px=int(dep_.sum()), r_px=r_, fiso=round(f_, 6)," + NL
           + "                               d_max=float(db_.max()) if db_.size else None, h_dep=h_.hexdigest(), h_bbox=hb_.hexdigest(), sig=sig_of(ti_)))" + NL)
ROW_NEW = '''            grp37 = None
            if a.tile_plan_splice:   # v37: per GROUP of the tile, the v35 hash over the group's own dependency set (+ dmf there)
                grp37 = {}
                for g37 in tiles[ti_]['groups']:
                    og37 = lab[sl_] == g37
                    hg37 = np.unique(lab_[og37 & ~seed_]); hg37 = hg37[hg37 > 0]
                    dg37 = ndimage.binary_dilation(np.isin(lab_, hg37) | og37, np.ones((3, 3), bool), iterations=r_)
                    h37 = _h35.sha256()
                    h37.update(json.dumps(dict(bbox=[y0_, y1_, x0_, x1_], r=r_, iso=iso33_plan[ti_]['sig'], group=int(g37)), sort_keys=True).encode())
                    h37.update(np.packbits(og37).tobytes()); h37.update(np.packbits(dg37).tobytes())
                    for nm_, arr_ in arrs35 + (('dmf', dmf),):
                        if arr_ is None:
                            h37.update(nm_.encode() + b':none')
                            continue
                        v_ = np.ascontiguousarray(np.asarray(arr_[sl_])[dg37])
                        h37.update(nm_.encode() + str(v_.dtype).encode()); h37.update(v_.tobytes())
                    grp37[str(int(g37))] = dict(px=int(og37.sum()), h=h37.hexdigest())
                    del og37, dg37
            rows35.append(dict(tile=ti_, bbox=[y0_, y1_, x0_, x1_], own_px=int(own_.sum()), dep_px=int(dep_.sum()), r_px=r_, fiso=round(f_, 6),
                               d_max=float(db_.max()) if db_.size else None, h_dep=h_.hexdigest(), h_bbox=hb_.hexdigest(), sig=sig_of(ti_),
                               **({'groups': grp37} if grp37 is not None else {})))
'''

DEC_OLD = ("                else:" + NL
           + "                    in35[r_['tile']] = '|in35:' + r_['h_dep'][:16]" + NL
           + "                    rer35.append(r_['tile'])" + NL)
DEC_NEW = DEC_OLD + '''            if a.tile_plan_splice:   # v37: keep the reference checkpoint of every re-rolled tile with a group to splice
                import shutil as _sh37
                for t37 in rer35:
                    q_ = ref35.get(t37); r_ = rows35[t37]
                    if q_ is None or 'groups' not in q_ or 'groups' not in r_ or list(q_['bbox']) != r_['bbox']:
                        continue
                    gs37 = [g_ for g_, e_ in r_['groups'].items() if q_['groups'].get(g_) == e_]
                    if not gs37:
                        continue
                    ck37 = work / f'tile_{t37:04d}.npz'; rk37 = work / f'tile_{t37:04d}_ref35.npz'
                    if not rk37.exists():
                        ok37 = False
                        if ck37.exists():
                            with np.load(ck37) as d_:
                                ok37 = [int(v_) for v_ in d_['bbox']] == r_['bbox'] and json.loads(str(d_['meta'])).get('sig') == q_['sig']
                        if not ok37:
                            raise SystemExit(f"REFUSED v37: tile {t37}: no reference checkpoint (tile_{t37:04d}.npz under the reference signature) to splice its unchanged groups {gs37} from")
                        _sh37.copyfile(ck37, rk37)
                    splice37[t37] = [int(g_) for g_ in gs37]
'''

REPEND_OLD = "                        seconds=round(time.perf_counter() - t35, 1), rows=rows35)" + NL
REPEND_NEW = (REPEND_OLD
              + "        if a.tile_plan_splice:" + NL
              + "            tp35_rep['splice_v37'] = dict(rule=\"v37: in a re-rolled tile, a group whose own-dependency-set hash and px equal the reference plan's keeps the reference checkpoint's heights (tile_NNNN_ref35.npz); the changed groups take the new run's\"," + NL
              + "                                          planned={str(k_): v_ for k_, v_ in splice37.items()})" + NL)

ASM_OLD = ("        d_ = np.load(work / f'tile_{ti:04d}.npz')" + NL
           + "        z[sl][own] = d_['z'][own]" + NL
           + "        ledger.append(json.loads(str(d_['meta'])))" + NL
           + "    t_grow = time.perf_counter() - t0" + NL)
ASM_NEW = ("        d_ = np.load(work / f'tile_{ti:04d}.npz')" + NL
           + "        z[sl][own] = d_['z'][own]" + NL
           + "        ledger.append(json.loads(str(d_['meta'])))" + NL
           + '''    if splice37:   # v37: the re-rolled tiles' unchanged groups take the reference checkpoint's heights (their inputs equal the reference's)
        sp37 = []
        for t37, gl37 in sorted(splice37.items()):
            y037, y137, x037, x137 = tiles[t37]['bbox']; sl37 = (slice(y037, y137), slice(x037, x137))
            with np.load(work / f'tile_{t37:04d}_ref35.npz') as d37:
                assert [int(v_) for v_ in d37['bbox']] == [y037, y137, x037, x137], f"v37: tile {t37}: the reference checkpoint's bbox"
                zr37 = np.array(d37['z'])
            zt37 = z[sl37]; n37 = 0; dm37 = 0.0
            for g37 in gl37:
                mg37 = lab[sl37] == g37
                if mg37.any():
                    dm37 = max(dm37, float(np.abs(zt37[mg37].astype(np.float64) - zr37[mg37].astype(np.float64)).max()))
                zt37[mg37] = zr37[mg37]; n37 += int(mg37.sum())
            sp37.append(dict(tile=int(t37), groups=gl37, px=n37, max_abs_change_undone_m=round(dm37, 3)))
            del zr37
        tp35_rep['splice_v37']['applied'] = sp37
        print('v37 splice:', sp37, flush=True)
'''
           + "    t_grow = time.perf_counter() - t0" + NL)

REPL = [(ARG_OLD, ARG_NEW), (CHK_OLD, CHK_NEW), (INIT_OLD, INIT_NEW), (ROW_OLD, ROW_NEW), (DEC_OLD, DEC_NEW), (REPEND_OLD, REPEND_NEW), (ASM_OLD, ASM_NEW)]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:100]!r}"
        text = text.replace(old, new, 1)
    assert text.count(HEAD_OLD) == 1 and 0 <= text.find(HEAD_OLD) < 60, "head docstring anchor"
    text = text.replace(HEAD_OLD, HEAD_NEW, 1)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v36.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v37.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3" + NL + '"""' + NL), "unexpected head"
    assert "sig_field_as" in text and "cearoi_s12_sheet_geom_v2" in text and "tile_plan_splice" not in text, "the source is not v36, or already v37"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src}")
    print("src sha256", hashlib.sha256(raw).hexdigest())
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
