"""Two R117 confirmation plates from saved source heights and exclusions.

Reuse the established house renderer, text flow and locator. No terrain edit.
"""
from pathlib import Path
import argparse
import json
import sys
import numpy as np
import rasterio
from rasterio.transform import Affine, from_bounds
from rasterio.warp import reproject, Resampling
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion, binary_dilation
from qualification_bank_20261111_r2 import text, locator, pictures, TITLE, FONT, SMALL
from qualification_bank_20261110 import root, b, read, sha, save

ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
a = ap.parse_args()
a.out.mkdir()
sys.stdout = (a.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (a.out/'stderr.txt').open('x', buffering=1)
folder = b/'uruguay_final_mask_r2_20261111/out'
r = read(folder/'REPORT.json')
verification = read(b/'uruguay_final_verify_20261111/out/REPORT.json')
assert verification['passed'] and verification['proposed_mask_sha256'] == r['masks_sha256']
assert sha(folder/'proposal_masks.npz') == r['masks_sha256']
with np.load(folder/'proposal_masks.npz') as f:
    m = {k: f[k] for k in f.files}
source = read(b/'uruguay_final_inventory_20261111/out/INVENTORY.json')['source_record']
assert sha(root/source['grid']) == source['grid_sha256']
with rasterio.open(root/source['grid']) as ds:
    z, valid, t = ds.read(1), ds.read_masks(1) != 0, ds.transform
with np.load(root/source['cache']) as f:
    oldphoto = f['photo']
with np.load(folder/'registered_imagery.npz') as f:
    photo = f['photo']
photo[:, ~m['image_coverage']] = oldphoto[:, ~m['image_coverage']]
manifest = read(b/'uruguay_final_imagery_r2_20261111/out/MANIFEST.json')
plates = []
insets = [('A', 110, 1400), ('B', 740, 1980)]

def decorate(pic, selected, removed, anchor, size=800):
    pic = np.array(Image.fromarray(pic).resize((size, size), Image.Resampling.LANCZOS))
    def nearest(mask):
        if mask.shape[0] > size:
            # Preserve every source-cell mark in the overview, even tiny
            # components. This is display coverage, not display-derived area.
            yy, xx = np.nonzero(mask)
            result = np.zeros((size, size), bool)
            result[yy*size//mask.shape[0], xx*size//mask.shape[1]] = True
            return result
        return np.asarray(Image.fromarray(mask).resize((size, size), Image.Resampling.NEAREST))
    cut, keep, prior = map(nearest, (removed, selected, anchor))
    pic[cut] = (pic[cut]*.7+np.array([245, 155, 30])*.3).astype('uint8')
    pic[keep & ~binary_erosion(keep)] = [210, 0, 130]
    pic[prior & ~binary_erosion(prior, iterations=2)] = [0, 175, 195]
    return pic

def pair(page, d, pics, top, span, labels):
    for x, pic, title in zip((30, 860), pics, labels):
        text(d, (x, top), title, width=64)
        page.paste(Image.fromarray(pic), (x, top+38))
        d.rectangle((x, top+38, x+800, top+838), outline='black')
        scale = 10 if span == 65 else .5
        length = int(800*scale/span)
        d.line((x, top+859, x+length, top+859), fill='black', width=5)
        text(d, (x+length+12, top+845), f'{scale:g} km', width=12)

def finish(page, name, purpose):
    path = a.out/name
    page.save(path)
    plates.append(dict(path=str(path.relative_to(root)), sha256=sha(path), dimensions=list(page.size), purpose=purpose))
    save(a.out/'PLATES.json', dict(plates=plates, layouts=len(plates), newly_admitted_area_km2=0,
                                 proposed_mask_sha256=r['masks_sha256'], proposed_addition_km2=r['proposed_addition_km2'],
                                 proposed_components=r['components'], overview_coverage='Every proposed source cell marks its display bin; nearby tiny components may share a bin. Areas come from saved masks, not the display.'))

removed = m['original_candidate'] & ~m['proposed_addition']
basepics = pictures(z, valid, photo, np.zeros(valid.shape, bool))
pics = [decorate(p, m['proposed_addition'], removed, m['prior_anchor']) for p in basepics]
page = Image.new('RGB', (2140, 1430), 'white')
d = ImageDraw.Draw(page)
text(d, (30, 20), '1 / 2 | Uruguay A1: exclusion-mask confirmation', TITLE, width=130)
text(d, (30, 68), f"Proposed addition: {r['proposed_addition_km2']:.6f} km2. No additional area is admitted yet.", FONT, width=130)
text(d, (30, 110), 'Full 65 x 65 km context; north up. Magenta = proposed edge; orange = newly excluded; cyan = accepted anchor.', width=160)
pair(page, d, pics, 155, 65, ['Saved 25 m DTM; fixed light 315/45; x2', '2017-2018 aerial mosaic; fine review tiles included'])
for ident, row, col in insets:
    for left in (30, 860):
        box = (left+col*800/2600, 193+row*800/2600,
               left+(col+120)*800/2600, 193+(row+120)*800/2600)
        d.rectangle(box, outline='#003cff', width=2)
        d.text((box[2]+4, box[1]), ident, font=FONT, fill='#003cff')
y = text(d, (1700, 165), 'Same Uruguay example, not a ninth example. Accepted 144 km2 anchor and all eight prior masks are unchanged.', width=33)
y = text(d, (1700, y+20), 'National photogrammetric MDT: native 2.5 m, retained 25 m. EGM2008 lineage. No source heights changed.', width=33)
y = text(d, (1700, y+20), f"{r['components_at_least_1km2']} components exceed 1 km2; largest {r['largest_component_km2']:.2f} km2. Another {r['components_under_1km2_area']:.2f} km2 lies in smaller fragments. Selection losses remain.", width=33)
y = text(d, (1700, y+20), 'Cuts use mapped cover/works, whole-candidate aerial review and conservative ambiguity buffers. They do not establish absolute height accuracy.', width=33)
locator(d, 1720, 850, source['centre_latlon'])
text(d, (30, 1060), f"Current A1: 6,920.196875 km2; deficit 853.803125 km2. If confirmed: {r['hypothetical_admitted_km2']:.6f} km2; deficit {r['hypothetical_shortfall_km2']:.6f} km2.", FONT, width=155)
text(d, (30, 1140), f"USGS supplies 92.72% now and {verification['hypothetical_usgs_percent']:.2f}% if confirmed. Four of five large source grids are USGS 3DEP.", width=155)
text(d, (30, 1195), 'Cultivation and minor works remain. This mask supports later natural-structure extraction; no exact copying, composition or fitting is released.', width=160)
text(d, (30, 1255), 'Confirm the exact proposed addition and exclusions shown here and in the paired details. Original held candidate: 578.805625 km2.', width=160)
text(d, (30, 1310), 'IDE Uruguay open geoservices; MVOT LCCS 2015; OPP/MTOP rural roads. Keep ATTRIBUTION.md with these plates.', width=160)
text(d, (30, 1355), 'Mask SHA-256: '+r['masks_sha256'], SMALL, width=160)
finish(page, 'confirm_uruguay_context.png', 'Exact full candidate, exclusions, prior anchor and area consequence')

page = Image.new('RGB', (2140, 2220), 'white')
d = ImageDraw.Draw(page)
text(d, (30, 20), '2 / 2 | Uruguay A1: retained terrain and exclusion details', TITLE, width=130)
text(d, (30, 65), 'Same mask as plate 1. Each pair covers 3 x 3 km, with unedited heights and registered aerial context.', FONT, width=140)
for i, (ident, row, col) in enumerate(insets):
    sl = np.s_[row:row+120, col:col+120]
    dt = t*Affine.translation(col, row)
    asset = next(v for v in manifest['assets'] if v['bbox_yxyx'][0] <= row and v['bbox_yxyx'][1] >= row+120
                 and v['bbox_yxyx'][2] <= col and v['bbox_yxyx'][3] >= col+120)
    with Image.open(root/asset['path']) as im:
        raw = np.asarray(im.convert('RGBA'))
    fine = np.zeros((800, 800, 3), 'uint8')
    for band in range(3):
        reproject(raw[:, :, band], fine[:, :, band],
                  src_transform=from_bounds(*asset['bbox_wgs84'], 1600, 1600), src_crs='EPSG:4326',
                  dst_transform=dt*Affine.scale(120/800), dst_crs=r['crs'],
                  resampling=Resampling.bilinear, num_threads=1)
    terrain = pictures(z[sl], valid[sl], photo[:, row:row+120, col:col+120], np.zeros((120, 120), bool))[0]
    pairpics = [decorate(p, m['proposed_addition'][sl], removed[sl], m['prior_anchor'][sl]) for p in (terrain, fine)]
    top = 145+i*990
    pair(page, d, pairpics, top, 3, [f'{ident}: saved 25 m DTM; enlarged', f'{ident}: aerial, requested 5 m sampling; enlarged'])
    x, y = dt*(60, 60)
    yy = text(d, (1700, top), f'Inset {ident}, located on plate 1. North up. UTM 21S centre {x:,.0f} E, {y:,.0f} N.', width=33)
    yy = text(d, (1700, yy+25), 'Magenta edges enclose the proposed addition. Orange marks exclusions from the original candidate. Remaining context is untinted.', width=33)
    yy = text(d, (1700, yy+25), 'Small tree stands, roads and farm works are visible. Bright/dark image screens mark uncertainty; they are not calibrated canopy or height-error estimates.', width=33)
    text(d, (1700, yy+25), 'Dated imagery cannot prove absence of all minor works. Source qualification limits and later no-copy morphology checks still apply.', width=33)
text(d, (30, 2140), 'IDE Uruguay national orthophotos 2017-2018 and national MDT. Two confirmation layouts; source-mask acceptance only.', width=155)
finish(page, 'confirm_uruguay_details.png', 'Two registered 3 km insets showing retained organization and excluded works')
(a.out/'ATTRIBUTION.md').write_text(
    '# Uruguay confirmation plate sources\n\n'
    'IDE Uruguay national MDT and 2017-2018 orthophotos; national hydrography, urban areas and road axes. '
    'Official open-geoservices listing: https://www.gub.uy/infraestructura-datos-espaciales/geoservicios-ide-uruguay\n\n'
    'MVOT/SIT LCCS 2015 land cover, and OPP/MTOP rural road mapping. '
    'Product lineage, request URLs, dates and raw hashes are retained in the final qualification record and source receipts. '
    'The global overview uses prior registered aerial context outside the fine review tiles. '
    'Requested image spacing is not a claim about native aerial resolution. '
    'The display overlays show proposed exclusions; source elevations are unchanged.\n', encoding='utf-8')
print(json.dumps(dict(layouts=len(plates), plates=plates)))
