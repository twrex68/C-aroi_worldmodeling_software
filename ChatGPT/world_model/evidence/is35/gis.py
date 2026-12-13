"""Write the 50 m numeric map using the project's separate GDAL runtime."""
import argparse
import json
from pathlib import Path

from affine import Affine
import numpy as np
import rasterio

SR='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'


def main(folder):
    meta=json.loads((folder/'grid.json').read_text(encoding='utf-8'))
    ground=np.load(folder/'ground.npy',mmap_mode='r')
    stage=np.load(folder/'stage.npy',mmap_mode='r')
    tif=folder/'island.tif'
    with rasterio.open(tif,'w',driver='GTiff',width=ground.shape[1],height=ground.shape[0],count=2,
                       dtype='float32',crs=SR,transform=Affine(*meta['transform']),nodata=np.nan,
                       compress='deflate',predictor=3,tiled=True,blockxsize=256,blockysize=256) as ds:
        ds.write(ground,1);ds.write(stage,2)
        ds.set_band_description(1,'Dry land elevation above Cearoi mean sea level (m)')
        ds.set_band_description(2,'Adjacent marine water surface (m)')
        ds.update_tags(island=meta['island'],registry=meta['registry'],datum='Cearoi mean sea level')
    with rasterio.open(tif) as ds:
        for _,window in ds.block_windows(1):
            ys,xs=window.toslices()
            np.testing.assert_array_equal(ds.read(1,window=window),ground[ys,xs])
            np.testing.assert_array_equal(ds.read(2,window=window),stage[ys,xs])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    main(p.parse_args().folder)
