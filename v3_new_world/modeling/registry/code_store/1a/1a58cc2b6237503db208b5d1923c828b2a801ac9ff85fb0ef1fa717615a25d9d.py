"""Cëaroi render engine v2 — CLI.

  python render.py                                   # house style C, lp_heart, 3200 px
  python render.py --region lp --width 8192          # 8K continent sheet (strip-tiled)
  python render.py --region 120,190,20,62 --width 4096 --styles AC
  python render.py --selftest                        # unit checks, no rendering
Outputs <v3>/layers/renders/hires/<region>_style<X>_<W>.jpg (+ .png with --png) and a .json sidecar.
"""
import argparse, json, os, time
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import core, terrain as tr, styles as st, hydrology as hy
from core import log, strips, Window

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    try:
        import matplotlib
        return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts/ttf/DejaVuSans.ttf"), sz)
    except Exception:
        return ImageFont.load_default()

def caption(pil, title, sub, km):
    w, h = pil.size; bar = max(44, w // 45)
    canvas = Image.new("RGB", (w, h + bar), (18, 22, 28)); canvas.paste(pil, (0, 0))
    d = ImageDraw.Draw(canvas); f1 = font(int(bar * 0.42)); f2 = font(int(bar * 0.26))
    d.text((bar * 0.4, h + bar * 0.08), title, fill=(236, 232, 222), font=f1)
    d.text((bar * 0.4, h + bar * 0.60), sub, fill=(170, 170, 170), font=f2)
    L = 100
    for cand in (100, 200, 250, 500, 1000, 2000, 5000):
        if cand / km > w / 10: break
        L = cand
    x1 = w - bar * 0.5; x0 = x1 - L / km; y = h + bar * 0.62
    d.rectangle([x0, y, x1, y + bar * 0.12], fill=(236, 232, 222))
    d.text((x0, h + bar * 0.1), f"{L} km  ({L*0.621:.0f} mi)", fill=(236, 232, 222), font=f2)
    return canvas

def backup_existing(fn_noext, out_dir):
    """Backup-before-overwrite (master prompt): an existing render with the same name moves to _pre-rerun/."""
    bk = os.path.join(out_dir, "_pre-rerun"); stamp = time.strftime("%Y%m%d-%H%M%S")
    for ext in (".jpg", ".png", ".json"):
        p = fn_noext + ext
        if os.path.exists(p):
            os.makedirs(bk, exist_ok=True)
            dst = os.path.join(bk, os.path.basename(fn_noext) + f"_prev-{stamp}" + ext)
            os.replace(p, dst); log("backed up", os.path.basename(p), "->", "_pre-rerun/")

def render_style(arrs, meta, P, style, ctx, strip_rows, deadline=None):
    """Strip-tiled, resumable style pass into a memory-mapped RGB buffer. Returns the buffer path when done."""
    H, W, km = meta["height"], meta["width"], meta["km"]
    win = Window(*meta["bounds"], W, lat_ts=meta["lat_ts"], height=H)
    fn = st.STYLES[style][1]
    margin = st.style_margin(style, km, ctx["ceiling"])
    mcol = min(W, int(np.ceil(margin / 16.0) * 16)) if meta.get("wrap") else 0
    cdir = os.path.join(P["cache"], f"terrain_{meta['region']}_{W}_{meta['key']}")
    import hashlib, inspect
    sig = hashlib.sha1((inspect.getsource(st) + json.dumps({k: v for k, v in ctx.items() if isinstance(v, (bool, int, float, str))},
                                                          sort_keys=True) + str(strip_rows)).encode()).hexdigest()[:10]
    buf_p = os.path.join(cdir, f"style{style}_{sig}_buffer.npy"); state_p = buf_p + ".json"   # style code/options change -> new buffer
    done = set(json.load(open(state_p))["done"]) if os.path.exists(state_p) else set()
    buf = np.load(buf_p, mmap_mode="r+") if os.path.exists(buf_p) else np.lib.format.open_memmap(buf_p, "w+", np.uint8, (H, W, 3))
    t0 = time.time()
    for a, b, r0, r1 in strips(H, rows=strip_rows, margin=margin):
        if r0 in done:
            continue
        sw = win.rows(a, b)
        T = {k: np.asarray(v[a:b]) for k, v in arrs.items()}
        if mcol:
            sw = sw.pad_cols(mcol)
            T = {k: core.wrap_pad(v, mcol) for k, v in T.items()}
        img = fn(T, sw, ctx)
        buf[r0:r1] = st.to_u8(img[r0 - a:r1 - a, mcol:mcol + W]); buf.flush()
        done.add(r0); json.dump({"done": sorted(done)}, open(state_p + ".tmp", "w")); os.replace(state_p + ".tmp", state_p)
        if deadline and time.time() > deadline and len(done) < len(list(strips(H, rows=strip_rows))):
            raise tr.Budget(f"style {style}: {len(done)} strips done")
    return buf_p, state_p

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="lp_heart", help="preset (%s) or 'lon0,lon1,lat0,lat1'" % ",".join(tr.REGIONS))
    ap.add_argument("--width", type=int, default=3200)
    ap.add_argument("--styles", default=st.HOUSE_STYLE); ap.add_argument("--root", default=None)
    ap.add_argument("--out", default=None); ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--no-cache", action="store_true"); ap.add_argument("--png", action="store_true", help="also write a lossless PNG master")
    ap.add_argument("--strip-rows", type=int, default=None, help="rows per strip (memory knob)")
    ap.add_argument("--time-budget", type=float, default=None,
                    help="seconds; checkpoint and exit with code 3 when exceeded (re-run the same command to continue)")
    ap.add_argument("--export-drainage", action="store_true", help="save provisional drainage for later L8 comparison")
    ap.add_argument("--l8", default=None, help="alternative L8 render-contract path")
    ap.add_argument("--no-pass-marks", action="store_true"); ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--write-l8-template", action="store_true", help="write an example L8 contract (labelled TEMPLATE) and exit")
    a = ap.parse_args()
    if a.selftest:
        import validate; raise SystemExit(0 if validate.run_all() else 1)
    root = core.find_root(a.root); P = core.paths(root, cache=a.cache_dir, out=a.out)
    if a.write_l8_template:
        os.makedirs(os.path.dirname(P["l8"]), exist_ok=True)
        p = P["l8"].replace(".npz", "_TEMPLATE.npz"); hy.write_l8_contract_template(p); log("wrote", p); return
    if a.strip_rows:
        core.CONFIG["strip_rows"] = a.strip_rows
    os.makedirs(P["out"], exist_ok=True)
    t0 = time.time(); deadline = (t0 + a.time_budget) if a.time_budget else None
    try:
        arrs, meta = tr.build_terrain(root, a.region, a.width, cache=not a.no_cache, cache_dir=a.cache_dir,
                                      export_drainage=a.export_drainage, l8_path=a.l8, time_budget=a.time_budget)
        dem = np.load(P["dem"])
        ctx = st.prepare_ctx(P, meta, dem); ctx["mark_passes"] = not a.no_pass_marks
        rname = meta["region"]; b = meta["bounds"]
        act = [p for p in meta["passes"] if "skipped" not in p]; okp = sum(p.get("preserved", False) for p in act)
        for s in a.styles:
            fn = os.path.join(P["out"], f"{rname}_style{s}_{meta['width']}_v{meta['engine']}")
            backup_existing(fn, P["out"])
            ts = time.time()
            buf_p, state_p = render_style(arrs, meta, P, s, ctx, core.CONFIG["strip_rows"],
                                          deadline=(deadline if deadline else None))
            img = np.load(buf_p, mmap_mode="r")
            hydro = "rivers from L8" if meta["hydro_mode"] == "l8" else "rivers provisional (pre-L8)"
            sub = (f"Cëaroi v3 · L3 topography & bathymetry · {rname} {b[0]:g}–{b[1]:g}°E {b[2]:g}–{b[3]:g}°N · "
                   f"{meta['km']:.2f} km/px · passes kept {okp}/{len(act)} · {hydro} · engine {meta['engine']}")
            pil = caption(Image.fromarray(np.asarray(img)), f"Style {s} — {st.STYLES[s][0]}", sub, meta["km"]); del img
            pil.save(fn + ".jpg", quality=93, subsampling=0)
            if a.png:
                pil.save(fn + ".png")
            json.dump(dict(_meta=meta["_meta"], style=s, style_name=st.STYLES[s][0], terrain_key=meta["key"],
                           hydro_mode=meta["hydro_mode"], passes=meta["passes"], stats=meta["stats"], engine=meta["engine"]),
                      open(fn + ".json", "w"), indent=1)
            del pil
            # the RGB buffer is byte-identical to the written image content; it is kept only if no lossless PNG exists
            if a.png:
                os.remove(buf_p); os.remove(state_p)
            log("wrote", fn + ".jpg", f"{time.time()-ts:.0f}s")
    except tr.Budget as ex:
        log(f"CHECKPOINT: {ex}. Re-run the same command to continue.")
        raise SystemExit(3)
    log(f"done in {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
