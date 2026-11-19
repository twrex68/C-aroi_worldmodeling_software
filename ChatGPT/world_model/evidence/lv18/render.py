"""lv18 render worker: the one counted screening layout (PIL house mechanics).

One sheet: a relative-height detail panel per retained window with slope
shading, per-panel 5 km scale bar and metrics caption, a failure/deferral
block, the provisional-screen note and the author question. House detail
style: tint relative to each panel's median, blue -40 m, cream 0, red +40 m;
grey = no data; no gap filling. render_r1 failed at startup before any image
(matplotlib absent by design); this version uses PIL like every house sheet.
"""
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

C_LO = np.array([0.28, 0.42, 0.72]); C_MID = np.array([0.96, 0.94, 0.88]); C_HI = np.array([0.72, 0.33, 0.28])

def font(sz, bold=False):
    try:
        return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf', sz)
    except Exception:
        return ImageFont.load_default()

def tint(rel):
    lo = rel < 0.5
    t = np.where(lo, rel * 2.0, (rel - 0.5) * 2.0)[..., None]
    return np.where(lo[..., None], C_LO * (1 - t) + C_MID * t, C_MID * (1 - t) + C_HI * t)

def panel_image(arr, dx, dy, width_px):
    ny, nx = arr.shape
    step = max(1, int(math.ceil(nx / width_px)))
    a = arr[::step, ::step].astype(np.float64)
    finite = np.isfinite(a)
    med = np.nanmedian(np.where(finite, a, np.nan))
    rel = np.clip((a - med + 40.0) / 80.0, 0.0, 1.0)
    rgb = tint(np.where(finite, rel, 0.5))
    gy, gx = np.gradient(np.where(finite, a, med), dy * step, dx * step)
    shade = np.clip(1.0 - np.hypot(gx, gy) * 4.0 * 2.0, 0.55, 1.0)
    rgb *= np.where(finite, shade, 1.0)[..., None]
    rgb[~finite] = (0.78, 0.78, 0.78)
    img = Image.fromarray((rgb * 255).astype(np.uint8))
    km_px = dx * step / 1000.0
    return img, km_px, med

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    rounddir = root / 'ChatGPT/world_model/evidence/lv18'
    screen = json.loads((rounddir / 'screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))
    windows = screen['windows']
    spec_all = json.loads((rounddir / 'WINDOWS.json').read_text(encoding='utf-8-sig'))['targets']
    notes = []
    seen = set()
    for f in sorted(rounddir.glob('fetch_r*/out/FETCH.json')):
        s = json.loads(f.read_text(encoding='utf-8-sig'))
        for t, r in s['targets'].items():
            if r['status'] != 'RETAINED' and (t, r['status']) not in seen:
                seen.add((t, r['status']))
                notes.append('%s [%s]: %s. %s' % (t, f.parent.parent.name, r['status'], str(r.get('detail', ''))[:170]))
    notes.append('nl (Netherlands polders): NOT FETCHED by design; engineered ground expected to fail works screening.')
    notes.append('render_r1: startup failure before any image (matplotlib absent by design); layout counter rolled back, failure retained; this PIL sheet is the one counted layout.')
    order = [t for t in spec_all if t in windows]
    cols, pw, ph = 3, 1150, 940
    cap_h, pad = 120, 24
    rows = math.ceil(len(order) / cols)
    head_h = 190
    notes_h = 70 + 26 * len(notes)
    W = cols * (pw + pad) + pad
    H = head_h + rows * (ph + cap_h + pad) + notes_h + 90
    sheet = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 20), 'Level-plain class screen: candidate windows (round lv18)', font=font(44, True), fill=(0, 0, 0))
    d.text((pad, 80), '18 November 2026 | D-40 to D-42 | Descriptive screen, no acceptance gate | No terrain, no source admission | One counted layout, no automatic retry', font=font(20), fill=(0, 0, 0))
    d.text((pad, 110), 'Panels: height relative to each panel median (blue -40 m, cream 0, red +40 m), slope shading 4x, grey = no data, no gap filling. North up; WGS84 boxes in captions.', font=font(20), fill=(0, 0, 0))
    d.text((pad, 140), 'Reference: the five retained tilted-plain examples fall 0.9 to 4.6 m per km; the Cearoi inland plain coarse surface falls 0.06 m per km. Provisional level screen: fall below 0.3 m per km.', font=font(20), fill=(0, 0, 0))
    for i, t in enumerate(order):
        w = windows[t]
        gx0 = pad + (i % cols) * (pw + pad)
        gy0 = head_h + (i // cols) * (ph + cap_h + pad)
        arr = np.load(root / w['grid'])
        dx, dy = w['cell_m']
        img, km_px, med = panel_image(arr, dx, dy, pw)
        scale = min(pw / img.width, ph / img.height)
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.NEAREST)
        km_px /= scale
        sheet.paste(img, (gx0, gy0))
        d.rectangle([gx0, gy0, gx0 + img.width - 1, gy0 + img.height - 1], outline=(60, 60, 60), width=2)
        bar = int(round(5000.0 / (km_px * 1000.0)))
        bx, by = gx0 + 18, gy0 + img.height - 26
        d.rectangle([bx, by, bx + bar, by + 6], fill=(0, 0, 0))
        d.rectangle([bx - 2, by - 26, bx + bar + 54, by + 10], outline=None)
        d.text((bx + bar + 8, by - 8), '5 km', font=font(18), fill=(0, 0, 0))
        d.text((gx0, gy0 - 0 + img.height + 8), '%s: %s' % (t, w['title']), font=font(22, True), fill=(0, 0, 0))
        bbox = spec_all[t]['bbox']
        lvl = 'LEVEL (screen)' if w['regional_fall_m_per_km'] < 0.3 else ('near level' if w['regional_fall_m_per_km'] < 0.6 else 'TILTED: behaves as the existing class')
        cap = ['lon %.2f..%.2f, lat %.2f..%.2f | cell %.1f m | median height %.1f m | %s' % (bbox[0], bbox[2], bbox[1], bbox[3], dx, w['height_median_m'], lvl),
               'regional fall %.3f m per km (azimuth %.0f) | 1 km relief median %.2f m, p90 %.2f m (%d complete windows)' % (w['regional_fall_m_per_km'], w['fall_azimuth_deg'], w.get('relief_median_m') or float('nan'), w.get('relief_p90_m') or float('nan'), w.get('complete_windows', 0)),
               'finite %.1f%% of %.0f km2 | %s' % (100 * w['finite_share'], w['area_km2'], w['native'][:84])]
        for j, line in enumerate(cap):
            d.text((gx0, gy0 + img.height + 38 + 24 * j), line, font=font(18), fill=(30, 30, 30))
    ny0 = head_h + rows * (ph + cap_h + pad) + 10
    d.text((pad, ny0), 'Not retained or adjusted this round (receipts in the round folder):', font=font(22, True), fill=(0, 0, 0))
    for j, n in enumerate(notes):
        d.text((pad + 14, ny0 + 34 + 26 * j), n, font=font(17), fill=(30, 30, 30))
    d.text((pad, H - 56), 'Which of these windows join the level-plain reference bank (per-window confirmation)?', font=font(28, True), fill=(0, 0, 0))
    img_path = a.out / 'REVIEW.png'
    sheet.save(img_path)
    with img_path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(), passed=True, image_saved=True,
                  image_sha256=digest, panels=order, not_retained=notes,
                  screen='ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json')
    (a.out / 'RENDER.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(image=str(img_path), sha256=digest, panels=len(order))))
    return 0

if __name__ == '__main__':
    sys.exit(main())
