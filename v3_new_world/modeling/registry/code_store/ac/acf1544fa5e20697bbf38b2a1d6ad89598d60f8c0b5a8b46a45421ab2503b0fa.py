#!/usr/bin/env python3
"""
make_mountain_lem_v35.py -- driver v35 = v34 + THE TILE PLAN (agent_M, 2026-10-01; R108-4: "rebuild, Islands should be cheap
in time/comput"): a rebuilt Stage C field re-rolls only the tiles whose inputs changed; the rest resume from the archived
checkpoints. Every flag off == v34 bit-exact (the new code runs only under the flags; the signature text is v34's).

Why. A tile's checkpoint is resumed when its stored bbox and signature equal the run's. v34's base signature is
f"{Path(a.field).resolve()}|{kalp}|...|flag suffixes": the FIELD'S PATH, no data hash. So (a) a changed field at the same
path would resume stale tiles (generations are never overwritten, so this does not happen in the chain), and (b) a new
field generation (a new path) changes EVERY tile's signature: the whole sheet re-runs (Kethara's refit 7.8 h, Kal Torith's
11.7 h) although three islands changed.

What v35 adds.
  --sig-field-as PATH   the base signature takes PATH (resolved) in place of --field's path (the field the archived tiles
                        were grown on), so a tile whose inputs did not change can resume.
  --tile-plan JSON      after planning the tiles, write per tile: bbox, own px, the base signature, and two input hashes:
                        h_dep = sha256 over the tile's DEPENDENCY SET -- the own cells, the non-seed cells 8-connected to
                        them (the engine's flood, receivers and diffusion reach no cell beyond a seed: water, the bbox
                        border, a canyon trunk), dilated by r = max(4, ceil(2 max(fiso, 1/fiso)) + 2) px (the resample
                        stencils: linear rows / columns and the 0.5 f Gaussians, truncate 4) -- of zs, km, u, accf, outl,
                        cls, the canyon trunk and the transient-upland mask, plus the own and dependency masks, the iso plan
                        and the FULL bbox of dmf (the diffusion substeps follow max(D) over the whole tile); h_bbox = sha256
                        over the full bbox of every input.
  --tile-plan-ref JSON  a reference plan (the archived run's, written by --plan-only on the field the tiles were grown on):
                        a tile whose bbox, base signature and h_dep equal the reference's keeps its signature (its checkpoint
                        resumes); any other tile gains '|in35:<h_dep[:16]>' (it re-rolls; its new checkpoint carries the
                        suffix, so a crash-resume of the same rebuild resumes it). With --tile-plan-strict, h_bbox decides.
  --plan-only           write --tile-plan and stop before any tile runs (no --out is written).
The report gains tile_plan_v35 (the rule, the re-rolled tiles, the tiles resumed although their bbox changed outside the
dependency set) when a plan flag is on.

Limit (stated in the report): the dependency set is exact for the engine's local operators; the priority-flood heap's order
among EQUAL keys can depend on cells outside it (a changed non-own cell is pushed into the same heap), which can move an
epsilon fill by eps x (diagonal - orthogonal) at an exact tie; --tile-plan-strict removes that by re-rolling every tile
whose bbox changed at all.

    python make_mountain_lem_v35.py [--src scripts/l3_mountain_lem_v34.py] [--out scripts/l3_mountain_lem_v35.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
NL = chr(10)

HEAD_OLD = 'v34 (2026-09-29, agent_J): THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1'
HEAD_NEW = ('v35 (2026-10-01, agent_M; R108-4): THE TILE PLAN -- --sig-field-as (the base tile signature takes the archived field\'s' + NL
            + 'path), --tile-plan / --tile-plan-ref / --tile-plan-strict / --plan-only (per tile an input hash over its dependency set:' + NL
            + 'the own cells, the non-seed cells connected to them, the resample stencil; a tile whose hash differs from the reference' + NL
            + 'plan\'s gains |in35:... and re-rolls, the rest resume). Every flag off == v34 bit-exact.' + NL
            + 'v34 (2026-09-29, agent_J): THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1')

ARG_ANCHOR = '    ap.add_argument("--hill-headroom", nargs="?", const="", default=None, help="v32 (R106-1, ADQ-135 a):'
ARG_PARSE = "    a = ap.parse_args()" + NL
ARG_ADD = ('    ap.add_argument("--sig-field-as", default=None, help="v35 (R108-4): the base tile signature takes this field path in place of --field\'s (the field the archived tiles were grown on; off = v34)")' + NL
           + '    ap.add_argument("--tile-plan", default=None, help="v35: write the per-tile plan (bbox, own px, base signature, the dependency-set input hash h_dep, the bbox hash h_bbox) to this json")' + NL
           + '    ap.add_argument("--tile-plan-ref", default=None, help="v35: a reference plan json: a tile whose bbox, base signature and h_dep equal the reference\'s resumes; any other gains |in35:... and re-rolls")' + NL
           + '    ap.add_argument("--tile-plan-strict", action="store_true", help="v35: with --tile-plan-ref, h_bbox decides (every tile whose bbox inputs changed at all re-rolls)")' + NL
           + '    ap.add_argument("--plan-only", action="store_true", help="v35: write --tile-plan and stop before any tile runs (nothing under --out)")' + NL)
ARG_CHECK = ("    if a.plan_only and not a.tile_plan:" + NL
             + '        raise SystemExit("REFUSED v35: --plan-only needs --tile-plan")' + NL
             + "    if a.tile_plan_strict and not a.tile_plan_ref:" + NL
             + '        raise SystemExit("REFUSED v35: --tile-plan-strict needs --tile-plan-ref")' + NL)

SIG_OLD = '    sig = f"{Path(a.field).resolve()}|{a.kalp}|'
SIG_NEW = '    sig = f"{(Path(a.sig_field_as) if a.sig_field_as else Path(a.field)).resolve()}|{a.kalp}|'

PLAN_ANCHOR = ("    # v11: the tiles run in parallel worker processes (--workers). Each tile is independent (exact under the group tiling)," + NL
               + "    # writes its own checkpoint, and a broken pool (a host crash) is rebuilt with its unfinished tiles resubmitted." + NL
               + "    todo = []" + NL)
PLAN_BLOCK = '''    # ---- v35 (R108-4): THE TILE PLAN. Per tile an input hash over its DEPENDENCY SET (the own cells, the non-seed cells
    # 8-connected to them -- a seed (water, the bbox border, a canyon trunk) ends the engine's flood, receivers and
    # diffusion -- dilated by the resample stencil), + the full bbox of dmf (the substeps follow max(D) over the tile).
    # With a reference plan, a tile whose bbox, base signature and h_dep equal the reference's resumes; the rest re-roll.
    tp35_rep = None; in35 = [''] * len(tiles)
    if a.tile_plan or a.tile_plan_ref or a.plan_only:
        import hashlib as _h35
        t35 = time.perf_counter()
        arrs35 = (('zs', zs), ('km', km), ('u', u), ('accf', accf), ('outl', outl), ('cls', cls), ('trunk', ctrunk), ('upl_tr', upl_tr))
        rows35 = []
        for ti_, t_ in enumerate(tiles):
            y0_, y1_, x0_, x1_ = (int(v_) for v_ in t_['bbox'])
            sl_ = (slice(y0_, y1_), slice(x0_, x1_))
            own_ = (tog[lab[sl_]] == ti_) & (lab[sl_] > 0)
            seed_ = np.array(outl[sl_], bool)
            seed_[0, :] = seed_[-1, :] = seed_[:, 0] = seed_[:, -1] = True
            seed_ &= ~own_ | np.isin(cls[sl_], (0, 1, 2))
            if ctrunk is not None:
                seed_ |= np.asarray(ctrunk[sl_], bool) & ~own_
            lab_, _n35 = ndimage.label(~seed_, np.ones((3, 3), bool))
            hit_ = np.unique(lab_[own_ & ~seed_]); hit_ = hit_[hit_ > 0]
            conn_ = np.isin(lab_, hit_) | own_
            f_ = float(iso33_plan[ti_]['fiso'])
            r_ = max(4, int(np.ceil(2.0 * max(f_, 1.0 / max(f_, 1e-9)))) + 2)
            dep_ = ndimage.binary_dilation(conn_, np.ones((3, 3), bool), iterations=r_)
            h_ = _h35.sha256(); hb_ = _h35.sha256()
            h_.update(json.dumps(dict(bbox=[y0_, y1_, x0_, x1_], r=r_, iso=iso33_plan[ti_]['sig']), sort_keys=True).encode())
            h_.update(np.packbits(own_).tobytes()); h_.update(np.packbits(dep_).tobytes())
            hb_.update(np.packbits(own_).tobytes())
            for nm_, arr_ in arrs35:
                if arr_ is None:
                    h_.update(nm_.encode() + b':none'); hb_.update(nm_.encode() + b':none')
                    continue
                ab_ = np.ascontiguousarray(np.asarray(arr_[sl_]))
                v_ = np.ascontiguousarray(ab_[dep_])
                h_.update(nm_.encode() + str(v_.dtype).encode()); h_.update(v_.tobytes())
                hb_.update(nm_.encode() + str(ab_.dtype).encode()); hb_.update(ab_.tobytes())
            db_ = np.ascontiguousarray(np.asarray(dmf[sl_]))
            h_.update(b'dmf' + str(db_.dtype).encode()); h_.update(db_.tobytes())
            hb_.update(b'dmf' + str(db_.dtype).encode()); hb_.update(db_.tobytes())
            rows35.append(dict(tile=ti_, bbox=[y0_, y1_, x0_, x1_], own_px=int(own_.sum()), dep_px=int(dep_.sum()), r_px=r_, fiso=round(f_, 6),
                               d_max=float(db_.max()) if db_.size else None, h_dep=h_.hexdigest(), h_bbox=hb_.hexdigest(), sig=sig_of(ti_)))
            del own_, seed_, lab_, conn_, dep_, db_
        rer35 = []; same35 = []; bbox35 = []; miss35 = []
        if a.tile_plan_ref:
            ref35 = {int(q_['tile']): q_ for q_ in json.loads(Path(a.tile_plan_ref).read_text(encoding='utf-8'))['tiles']}
            key35 = 'h_bbox' if a.tile_plan_strict else 'h_dep'
            for r_ in rows35:
                q_ = ref35.get(r_['tile'])
                if q_ is None:
                    miss35.append(r_['tile'])
                ok_ = q_ is not None and list(q_['bbox']) == r_['bbox'] and q_['sig'] == r_['sig'] and q_[key35] == r_[key35]
                if ok_:
                    same35.append(r_['tile'])
                    if q_['h_bbox'] != r_['h_bbox']:
                        bbox35.append(r_['tile'])
                else:
                    in35[r_['tile']] = '|in35:' + r_['h_dep'][:16]
                    rer35.append(r_['tile'])
        tp35_rep = dict(rule="v35: per tile sha256 over the dependency set (own cells + non-seed cells 8-connected to them, dilated by r px) of zs/km/u/accf/outl/cls/trunk/upl_tr + the full bbox of dmf (h_dep); "
                             "a tile whose bbox, base signature and h_dep (h_bbox with --tile-plan-strict) equal the reference plan's resumes, any other gains |in35:<h_dep[:16]> and re-rolls",
                        limit="the priority-flood heap's order among exactly equal keys can depend on changed cells outside the dependency set (an eps-level fill difference at a tie); --tile-plan-strict re-rolls every tile whose bbox changed",
                        sig_field_as=(str(Path(a.sig_field_as).resolve()) if a.sig_field_as else None), plan=a.tile_plan, ref=a.tile_plan_ref, strict=bool(a.tile_plan_strict),
                        tiles=len(tiles), rerolled=rer35, resumed_inputs_same=len(same35), resumed_bbox_changed_outside_dependency=bbox35, ref_missing=miss35,
                        seconds=round(time.perf_counter() - t35, 1), rows=rows35)
        if a.tile_plan:
            Path(a.tile_plan).parent.mkdir(parents=True, exist_ok=True)
            Path(a.tile_plan).write_text(json.dumps(dict(producer=Path(__file__).name, slug=slug, field=str(Path(a.field).resolve()), sig_base=sig,
                                                        sig_field_as=tp35_rep['sig_field_as'], tiles=rows35), indent=1), encoding='utf-8')
        print('v35 tile plan:', {k_: v_ for k_, v_ in tp35_rep.items() if k_ not in ('rows', 'rule', 'limit')}, flush=True)
        if a.plan_only:
            print(f'v35 plan only: {len(tiles)} tiles planned -> {a.tile_plan}; nothing run, nothing written under --out', flush=True)
            return
        sig_of35 = sig_of

        def sig_of(ti_):
            """v35: the base signature + |in35:... for a tile the plan re-rolls (else the base signature: it resumes)."""
            return sig_of35(ti_) + in35[ti_]
'''

REP_OLD = "**({'iso_inverse_v33': iso33_rep} if iso33_rep is not None else {}), gates=g,"
REP_NEW = "**({'iso_inverse_v33': iso33_rep} if iso33_rep is not None else {}), **({'tile_plan_v35': tp35_rep} if tp35_rep is not None else {}), gates=g,"


def build(text):
    # the arguments: after the --hill-headroom argument line, before parse_args; the refusals after parse_args
    i = text.find(ARG_ANCHOR)
    assert i >= 0 and text.count(ARG_ANCHOR) == 1, "argument anchor"
    j = text.find(NL, i) + 1
    assert text[j:j + len(ARG_PARSE)] == ARG_PARSE, "parse_args does not follow the --hill-headroom argument"
    text = text[:j] + ARG_ADD + ARG_PARSE + ARG_CHECK + text[j + len(ARG_PARSE):]
    for old, new in ((SIG_OLD, SIG_NEW), (PLAN_ANCHOR, PLAN_BLOCK + PLAN_ANCHOR), (REP_OLD, REP_NEW)):
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    assert text.count(HEAD_OLD) == 1 and 0 <= text.find(HEAD_OLD) < 200, "head docstring anchor"
    text = text.replace(HEAD_OLD, HEAD_NEW, 1)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v34.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v35.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3" + NL + '"""' + NL), "unexpected head"
    assert "SGEO" in text and "sig_field_as" not in text, "the source is not v34, or already v35"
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
