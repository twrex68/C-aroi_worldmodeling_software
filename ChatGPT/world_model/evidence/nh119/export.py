"""Export actual native terrain in a clearly identified local metre frame."""
import json
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


LOCAL = ('LOCAL_CS["Three-family mechanical terrain development",'
         'LOCAL_DATUM["Relative development datum",0],UNIT["metre",1],'
         'AXIS["Local easting",EAST],AXIS["Local northing",NORTH]]')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base = a.out.parents[1]
    config = json.loads((base/'VIEW_CONFIG.json').read_bytes())
    outputs = []
    for job in config['jobs']:
        folder = base/job/'out'
        build = json.loads((folder/'BUILD.json').read_bytes())
        assert file_identity(folder/'terrain.npz') == build['terrain']
        with np.load(folder/'terrain.npz') as data:
            elevation = data['elevation'][::-1].astype('float32')
            cover = data['cover'][::-1].astype('float32')
            x, y = data['x'], data['y']
        destination = a.out/(build['family']+'-50m.tif')
        profile = dict(driver='GTiff', height=elevation.shape[0], width=elevation.shape[1],
            count=2, dtype='float32', nodata=-9999., compress='deflate', predictor=3,
            tiled=True, blockxsize=256, blockysize=256, crs=LOCAL,
            transform=from_origin(x[0]-25., y[-1]+25., 50., 50.))
        with rasterio.open(destination, 'w', **profile) as ds:
            ds.write(elevation, 1)
            ds.write(cover, 2)
            ds.set_band_description(1, 'Actual terrain elevation (m, relative local datum)')
            ds.set_band_description(2, 'Mobile sediment thickness (m)')
            ds.set_band_unit(1, 'm')
            ds.set_band_unit(2, 'm')
            ds.update_tags(PRODUCTION_USE='HELD_FOR_THREE_FAMILY_SHAPE_REVIEW',
                GEOGRAPHY='Manufactured local domain, not a geolocated LP district',
                SOURCE_BUILD=str(folder/'BUILD.json'), NATIVE_SPACING_M='50')
        with rasterio.open(destination) as ds:
            np.testing.assert_array_equal(ds.read(1), elevation)
            assert ds.transform.a == 50. and ds.transform.e == -50.
        outputs.append(dict(family=build['family'], path=str(destination),
            identity=file_identity(destination), build=file_identity(folder/'BUILD.json')))
    (a.out/'EXPORT.json').write_text(json.dumps(dict(outputs=outputs,
        author_accepted=False, actual_terrain=True, no_world_binding=True), indent=2)+'\n')


if __name__ == '__main__':
    dispatch(main)
