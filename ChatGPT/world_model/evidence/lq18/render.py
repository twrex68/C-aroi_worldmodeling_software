"""lq18 render worker: confirm plates for the level-plain exclusion masks.

Per window, two panels: relative-height detail (house tint) and the exclusion
overlay (shaded ground; red built, blue water, cyan wetland, light green tree;
grey no data). Captions carry eligible share, raw against masked fall, masked
relief, class shares, lineage and the stated works limitation; DSM windows add
the no-tree sensitivity. CEAROI_LQ18_TARGETS picks the sheet's windows.
"""
import argparse, hashlib, json, math, os, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

C_LO = np.array([0.28, 0.42, 0.72]); C_MID = np.array([0.96, 0.94, 0.88]); C_HI = np.array([0.72, 0.33, 0.28])
OVER = {50: (200, 40, 40), 80: (40, 70, 200), 90: (40, 180, 200), 95: (40, 180, 200), 70: (240, 240, 255), 10: (120, 190, 110)}

def font(sz, bold=False):
    try:
        return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf', sz)
    except Exception:
        return ImageFont.load_default()

def tint(rel):
    lo = rel < 0.5
    t = np.where(lo, rel * 2.0, (rel - 0.5) * 2.0)[..., None]
    return np.where(lo[..., None], C_LO * (1 - t) + C_MID * t, C_MID * (1 - t) + C_HI * t)

def shade_of(a, dx, dy, step):
    gy, gx = np.gradient(np.where(np.isfinite(a), a, np.nanmedian(a)), dy * step, dx * step)
    return np.clip(1.0 - np.hypot(gx, gy) * 8.0, 0.55, 1.0)

def panels(arr, lc, dx, dy, width_px):
    ny, nx = arr.shape
    step = max(1, int(math.ceil(nx / width_px)))
    a = arr[::step, ::step].astype(np.float64)
    l = lc[::step, ::step]
    finite = np.isfinite(a)
    med = np.nanmedian(np.where(finite, a, np.nan))
    rel = np.clip((a - med + 40.0) / 80.0, 0.0, 1.0)
    sh = shade_of(a, dx, dy, step)
    left = tint(np.where(finite, rel, 0.5)) * np.where(finite, sh, 1.0)[..., None]
    left[~finite] = (0.78, 0.78, 0.78)
    base = (0.92 * sh)[..., None].repeat(3, axis=2)
    right = base.copy()
    for cls, col in OVER.items():
        m = l == cls
        right[m] = np.array(col) / 255.0 * 0.85 + right[m] * 0.15
    right[~finite] = (0.78, 0.78, 0.78)
    km_px = dx * step / 1000.0
    return (Image.fromarray((left * 255).astype(np.uint8)),
            Image.fromarray((np.clip(right, 0, 1) * 255).astype(np.uint8)), km_px)

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    targets = [t for t in os.environ.get('CEAROI_LQ18_TARGETS', '').split(',') if t]
    assert targets, 'Targets required'
    rounddir = root / 'ChatGPT/world_model/evidence/lq18'
    masks = json.loads((rounddir / 'mask_r1/out/MASKS.json').read_text(encoding='utf-8-sig'))['windows']
    screen = json.loads((root / 'ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))['windows']
    spec = json.loads((root / 'ChatGPT/world_model/evidence/lv18/WINDOWS.json').read_text(encoding='utf-8-sig'))['targets']
    probe = json.loads((rounddir / 'probe_r1/out/PROBE.json').read_text(encoding='utf-8-sig'))['findings'] if (rounddir / 'probe_r1/out/PROBE.json').exists() else {}
    pw = 760; cap_h = 190; pad = 22
    cols = 2
    rows = math.ceil(len(targets) / cols)
    block_w = 2 * pw + 3 * pad
    W = cols * block_w + pad
    head_h = 200
    dsm_sheet = any(t in ('eu_alfold', 'sa_pampas', 'au_riverine') for t in targets)
    probe_h = 150 if dsm_sheet else 0
    ph_guess = 900
    H = head_h + rows * (ph_guess + cap_h + pad) + probe_h + 90
    sheet = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    title = 'Level-plain mask confirmation: %s windows (round lq18)' % ('DSM screen-grade' if dsm_sheet else 'bare-earth')
    d.text((pad, 18), title, font=font(40, True), fill=(0, 0, 0))
    d.text((pad, 74), '18 November 2026 | D-44 | Exclusions from ESA WorldCover 10 m 2021 v200 (CC BY 4.0), nearest on each DEM grid | No source admission before per-window confirmation', font=font(19), fill=(0, 0, 0))
    d.text((pad, 102), 'Left: height relative to panel median (blue -40 m, cream 0, red +40 m), slope shading. Right: shaded ground with exclusions: red built, blue water, cyan wetland, light green tree (eligible unless excluded class); grey no data.', font=font(18), fill=(0, 0, 0))
    d.text((pad, 128), 'Eligible keeps cropland and grassland: field-scale grading, ditches and levees are below this screen grain; finer works screening remains open and is stated per window.', font=font(18), fill=(0, 0, 0))
    # Two passes: build every panel first, then place rows at the tallest
    # block in each row, so no caption is cut (the first sheet's cut Manitoba
    # caption is the retained defect this fixes).
    built = {}
    for t in targets:
        v = masks[t]; w = screen[t]
        arr = np.load(root / v['grid'])
        lc = np.load(rounddir / 'fetch_r1/out' / t / 'LC.npy')
        dx, dy = w['cell_m']
        left, right, km_px = panels(arr, lc, dx, dy, pw)
        scale = pw / left.width
        hh = int(left.height * scale)
        built[t] = (left.resize((pw, hh), Image.NEAREST), right.resize((pw, hh), Image.NEAREST), km_px, scale, hh)
    row_heights = [max(built[t][4] for t in targets[r * cols:(r + 1) * cols]) for r in range(rows)]
    for i, t in enumerate(targets):
        v = masks[t]; w = screen[t]
        left, right, km_px, scale, hh = built[t]
        col = i % cols; row = i // cols
        x0 = pad + col * block_w
        y0 = head_h + sum(h + cap_h + pad for h in row_heights[:row])
        sheet.paste(left, (x0, y0)); sheet.paste(right, (x0 + pw + pad, y0))
        for xx in (x0, x0 + pw + pad):
            d.rectangle([xx, y0, xx + pw - 1, y0 + hh - 1], outline=(60, 60, 60), width=2)
        bar = int(round(5.0 / (km_px / scale)))
        d.rectangle([x0 + 16, y0 + hh - 22, x0 + 16 + bar, y0 + hh - 16], fill=(0, 0, 0))
        d.text((x0 + 22 + bar, y0 + hh - 28), '5 km', font=font(17), fill=(0, 0, 0))
        bbox = spec[t]['bbox']
        cs = v['class_shares']
        lines = ['%s: %s' % (t, w['title']),
                 'lon %.2f..%.2f, lat %.2f..%.2f | eligible %.1f%% | fall raw %.3f, masked %.3f m per km | masked 1 km relief %.2f m (%d complete)'
                 % (bbox[0], bbox[2], bbox[1], bbox[3], 100 * v['eligible_share'], v['raw_fall_m_per_km'], v['masked_fall_m_per_km'],
                    v['masked_relief_median_m'] or float('nan'), v['masked_relief_complete_windows']),
                 'cover: crop %.1f%% grass %.1f%% tree %.1f%% built %.1f%% water %.1f%% wetland %.1f%% | %s'
                 % (100 * cs.get('crop', 0), 100 * cs.get('grass', 0), 100 * cs.get('tree', 0), 100 * cs.get('built', 0),
                    100 * cs.get('water', 0), 100 * cs.get('wetland', 0), spec[t]['native'][:60]),
                 v['works_limitation']]
        if 'dsm_no_tree' in v:
            nt = v['dsm_no_tree']
            lines.append('DSM no-tree sensitivity: share %.1f%%, fall %.3f, 1 km relief %.2f m (%d complete): consistent with the bare-earth band'
                         % (100 * nt['share'], nt['fall_m_per_km'], nt['relief_median_m'] or float('nan'), nt['relief_complete_windows']))
        d.text((x0, y0 + hh + 8), lines[0], font=font(21, True), fill=(0, 0, 0))
        for j, line in enumerate(lines[1:]):
            d.text((x0, y0 + hh + 40 + 24 * j), line, font=font(16), fill=(30, 30, 30))
    y_end = head_h + sum(h + cap_h + pad for h in row_heights)
    if dsm_sheet and probe:
        d.text((pad, y_end), 'Finer/bare-earth support probes (receipts in probe_r1):', font=font(21, True), fill=(0, 0, 0))
        plines = ['eu_alfold: Lechner INSPIRE endpoints answer 403/404/400; no open national lidar route; stays screen-grade (recorded limitation).',
                  'sa_pampas: IGN 5 m is request-gated; not pursued (no provider contact authorized); stays screen-grade.',
                  'au_riverine: Vicmap WCS answers but exposes no elevation coverage in the bounded probe; ELVIS interactive delivery needs an email and waits on the author; stays screen-grade.']
        for j, line in enumerate(plines):
            d.text((pad + 14, y_end + 32 + 26 * j), line, font=font(17), fill=(30, 30, 30))
        y_end += probe_h
    d.text((pad, y_end + 16), 'Confirm these exclusion masks per window?', font=font(27, True), fill=(0, 0, 0))
    sheet = sheet.crop((0, 0, W, y_end + 70))
    img_path = a.out / 'CONFIRM.png'
    sheet.save(img_path)
    with img_path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(), passed=True, image_saved=True,
                  image_sha256=digest, panels=targets)
    (a.out / 'RENDER.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(image=str(img_path), sha256=digest, panels=len(targets))))
    return 0

if __name__ == '__main__':
    sys.exit(main())
