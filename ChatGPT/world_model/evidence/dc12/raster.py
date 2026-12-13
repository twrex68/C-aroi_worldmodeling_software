"""Stream the verified GeoTIFF to the same owner's parent process."""
import os,sys
from pathlib import Path
import numpy as np
import rasterio
from world_model.obligations import declared
declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
with rasterio.open(sys.argv[1]) as ds:
    np.save(sys.stdout.buffer,np.asarray(list(ds.transform)[:6]))
    np.save(sys.stdout.buffer,ds.read())
