"""Internal physical-scale views of actual generated surfaces, no acceptance."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def shade(z, pitch=50.):
    # Row order is north-up at this boundary. Physical F3/Boulder light, no VE.
    gy, gx = np.gradient(z, pitch)
    gy = -gy
    light = (.42*gx+.57*gy+.70)/np.sqrt(1.+gx*gx+gy*gy)
    brightness = np.clip(1.+.64*(light-.70), .58, 1.27)
    datum = np.percentile(z, 2)
    palette = np.array([[191,189,157],[176,179,145],[158,165,135],[155,157,136],
                        [177,173,151],[214,206,183],[240,236,221]])
    stops = [0, 100, 250, 500, 800, 1200, 1800]
    rgb = np.stack([np.interp(z-datum, stops, palette[:, k]) for k in range(3)], axis=-1)
    return np.uint8(np.clip(rgb*brightness[..., None], 0, 255))


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base = a.out.parents[1]
    config = json.loads((base/'VIEW_CONFIG.json').read_bytes())
    rows = config['jobs']
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 23)
    small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 18)
    canvas = Image.new('RGB', (2000, 180+len(rows)*760), 'white')
    draw = ImageDraw.Draw(canvas)
    draw.text((25, 15), 'ACTUAL NATIVE TERRAIN | internal whole-landform inspection', font=font, fill='black')
    draw.text((25, 52), 'Manufactured development domains, not LP placements. Same physical light as F3/Boulder; no vertical exaggeration.', font=small, fill='black')
    records = []
    for row, job in enumerate(rows):
        source = base/job/'out'
        with np.load(source/'terrain.npz') as data:
            z = data['elevation'][::-1].copy()
            initial = data['initial'][::-1].copy()
            cover = data['cover'][::-1].copy()
            water = data['water_stage'][::-1].copy() if 'water_stage' in data else np.full(z.shape, np.nan)
        build = json.loads((source/'BUILD.json').read_bytes())
        family = build['family']
        y = 105+row*760
        draw.text((25, y), family.replace('_', ' ')+' | '+job, font=font, fill='black')
        draw.text((25, y+31), '50 m DEM, 32 km whole-domain view; exterior is a manufactured open boundary.', font=small, fill='black')
        rgb = shade(z)
        wet = np.isfinite(water) & (water > z+1.e-5)
        rgb[wet] = [65, 140, 166]
        panel = Image.fromarray(rgb)
        canvas.paste(panel, (25, y+65))
        bar_y = y+65+panel.height-20
        draw.line((45, bar_y, 145, bar_y), fill='black', width=3)
        draw.text((45, bar_y-25), '5 km', font=small, fill='black')
        # The same 8 km centre frame for before/after; no detail interpolation.
        n = z.shape[0]
        r, c = n//2-80, n//2-80
        for col, (name, terrain) in enumerate((('Inherited construction', initial), ('Current complete terrain', z))):
            px = 715+col*610
            draw.text((px, y+40), name+' | same 8 km', font=small, fill='black')
            detail_rgb = shade(terrain) if col == 0 else rgb
            piece = Image.fromarray(detail_rgb[r:r+160, c:c+160]).resize((560, 560), Image.Resampling.NEAREST)
            canvas.paste(piece, (px, y+75))
            draw.line((px+20, y+610, px+90, y+610), fill='black', width=3)
            draw.text((px+20, y+580), '1 km', font=small, fill='black')
        draw.rectangle((25+c, y+65+r, 25+c+160, y+65+r+160), outline='black', width=2)
        draw.text((715, y+657), 'Range %.1f to %.1f m; cover p99/max %.2f / %.2f m' %
            (z.min(), z.max(), *np.percentile(cover, [99, 100])), font=small, fill='black')
        draw.text((715, y+685), 'Elevation is generated geometry. Colour is display only. No shape acceptance inferred.', font=small, fill='black')
        records.append(dict(job=job, terrain=file_identity(source/'terrain.npz'), build=file_identity(source/'BUILD.json')))
    target = a.out/'ACTUAL-TERRAIN.png'
    canvas.save(target)
    (a.out/'VIEW.json').write_text(json.dumps(dict(records=records, file=file_identity(target),
        native_pitch_m=50, height_exaggeration=1, internal_only=True, acceptance=False), indent=2)+'\n')


if __name__ == '__main__':
    dispatch(main)
