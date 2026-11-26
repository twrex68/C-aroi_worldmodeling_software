"""Evaluate one native receiver as a local sea-ownership control on saved charts."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_propagation
import cearoi_metric_v1 as planet
import cearoi_world_stitch_lib_v1 as tiles

D = Path(__file__).resolve().parent
NJ = D.parent / 'nj21'
sys.path.insert(0,str(NJ))
from join import ROOT, inventoried, output, read, save


def main(out):
    controls = read(D.parent/'fm14/marine_r1/out/MARINE_CONTROLS.json')['inputs']
    receipt = next(s for s in controls if 'kunis_boundary_registration.json' in s['path'])
    assert tiles.sha256(ROOT/receipt['path']) == receipt['sha256']
    spec = read(ROOT/receipt['path'])
    reg = spec['registration']
    fill = spec['candidate_fill']
    assert reg['scale'] == 1 and tiles.sha256(ROOT/fill['mask_path']) == fill['mask_sha256']
    with Image.open(ROOT/fill['mask_path']) as im:
        mask = np.asarray(im.convert('L')) != 0
    assert tiles.sha256(ROOT/spec['source_snapshot']) == spec['source_sha256']
    with Image.open(ROOT/spec['source_snapshot']) as im:
        colors = [list(im.getpixel((x-reg['translation_world_x'],1908-reg['translation_world_y']))) for x in (2049,2048)]
    records = []
    for tile in inventoried(NJ,'join_r1/out/JOINS.json')['records']:
        if not tile['tile_id'].endswith('_corprey'):
            continue
        p = NJ/'join_r1/out'/tile['file']
        assert tiles.sha256(p)==tile['file_sha256']
        f,m = tiles.read_tile(p)
        r,c = m['port_rc']
        yy,xx = np.indices(f['native_class'].shape)
        along = (yy-r+.5)*m['pitch_m']
        cross = (xx-c)*m['pitch_m']
        lat0,lon0 = m['origin_latlon']
        south,east = m['along_south_east']
        lat = lat0-(along*south-cross*east)/(1000*planet.KM_PER_DEG)
        lon = lon0+(along*east+cross*south)/(1000*planet.ew_km_per_deg(lat0))
        w,h = reg['world_size_px']
        x = np.floor(lon*w/360).astype(int)-reg['translation_world_x']
        y = np.floor((planet.WORLD_LAT_MAX-lat)*h/(2*planet.WORLD_LAT_MAX)).astype(int)-reg['translation_world_y']
        raw = mask[y,x]
        wet = (f['native_class']==0)&(f['lake_id']==0)
        base = raw & wet
        sy,sx = f['route_yx'][-1]
        eligible = wet & (f['source_y']==sy) & (f['source_x']==sx)
        # Only the terminal ocean cell can inherit Kunis, from a mapped wet seed.
        owned = binary_propagation(base & eligible,mask=eligible)
        f.update(registered_fill=raw,kunis_without_control=base,kunis_with_control=base|owned)
        records.append(tiles.write_tile(out,tile['tile_id'],f,m,sorted(f)))
    save(out/'CONTROL_TILES.json',dict(records=records,source_pixels_rgba_or_rgb=colors,
         world_size=reg['world_size_px'],translation=[reg['translation_world_x'],reg['translation_world_y']],
         fill_method=fill['method'],fill_sha256=fill['mask_sha256']))

if __name__=='__main__':
    main(output())
