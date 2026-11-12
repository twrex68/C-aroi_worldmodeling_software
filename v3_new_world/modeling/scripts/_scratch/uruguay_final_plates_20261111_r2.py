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
    save(a.out/('PLATES_'+str(len(plates))+'.json'), dict(plates=plates, layouts=len(plates), newly_admitted_area_km2=0,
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
text(d, (1700, 740), 'Gray = absent in this extension grid. The accepted anchor is preserved separately.', width=33)
locator(d, 1720, 875, source['centre_latlon'])
text(d, (30, 1060), f"Current A1: 6,920.196875 km2; deficit 853.803125 km2. If confirmed: {r['hypothetical_admitted_km2']:.6f} km2; deficit {r['hypothetical_shortfall_km2']:.6f} km2.", FONT, width=155)
text(d, (30, 1140), f"USGS supplies 92.72% now and {verification['hypothetical_usgs_percent']:.2f}% if confirmed. Four of five large source grids are USGS 3DEP.", width=155)
text(d, (30, 1195), 'Cultivation and minor works remain. This mask supports later natural-structure extraction; no exact copying, composition or fitting is released.', width=160)
text(d, (30, 1255), 'Confirm the exact proposed addition and exclusions shown here and in the paired details. Original held candidate: 578.805625 km2.', width=160)
text(d, (30, 1310), 'IDE Uruguay open geoservices; MVOT LCCS 2015; OPP/MTOP rural roads. Keep ATTRIBUTION.md with these plates.', width=160)
text(d, (30, 1355), 'Mask SHA-256: '+r['masks_sha256'], SMALL, width=160)
finish(page, 'confirm_uruguay_context.png', 'Exact full candidate, exclusions, prior anchor and area consequence')

# Reuse the already rendered detail plate; do not spend a fourth layout.
prior = b/'uruguay_final_plates_20261111/out/confirm_uruguay_details.png'
with Image.open(prior) as im:
    assert im.size == (2140, 2220)
    dimensions = list(im.size)
plates.append(dict(path=str(prior.relative_to(root)), sha256=sha(prior), dimensions=dimensions,
                   purpose='Retained first-run detail plate; metadata-only recovery'))
save(a.out/'PLATES.json', dict(plates=plates, layouts_this_owner=1, layouts_this_round=3,
                             failed_owner_rendered_layouts=2, proposed_mask_sha256=r['masks_sha256'],
                             proposed_addition_km2=r['proposed_addition_km2'],
                             overview_coverage='Every proposed source cell marks its display bin; small nearby components may share bins.',
                             metadata_failure='Original exclusive-create JSON helper refused the second manifest write after both images had been saved. Original files and failure retained.'))
(a.out/'ATTRIBUTION.md').write_text('# Uruguay confirmation plate sources\n\nIDE Uruguay national MDT and 2017-2018 national orthophotos; national hydrography, urban areas and road axes. Official open-geoservices listing: https://www.gub.uy/infraestructura-datos-espaciales/geoservicios-ide-uruguay\n\nMVOT/SIT LCCS 2015 land cover, and OPP/MTOP rural road mapping. Dates, request URLs and raw hashes are retained in the final qualification record and receipts. The overview uses prior registered aerial context outside the fine review tiles. Requested image spacing is not native resolution. Gray means missing values in the extension raster; the separately preserved accepted anchor is unchanged. Orange and magenta are review overlays, not changed heights.\n', encoding='utf-8')
print(json.dumps(dict(plates=plates, layouts=1)))