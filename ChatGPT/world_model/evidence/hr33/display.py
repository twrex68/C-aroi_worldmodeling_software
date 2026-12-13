"""Make a transparent, georeferenced ArcGIS relief layer for the entire verified hill district."""
import os
from pathlib import Path
import tempfile

import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from rasterio.windows import Window
from scipy.ndimage import distance_transform_edt

from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(POLICY)['destination'])
    checked=load_json(HERE/'check_r1/out/READBACK.json')
    receipt=load_json(store/checked['manifest'])
    profile=checked['terrain'];source=store/profile;ident=receipt['files'][profile]
    assert file_identity(source)==ident
    folder=data/'LP-review-data/ArcGIS'/('LP-35-65-hill-country-'+ident['sha256'][:10])
    folder.mkdir(parents=True,exist_ok=True)
    output=folder/'35-65 hill country shaded relief.tif'
    with tempfile.TemporaryDirectory(dir=folder) as tmp,rasterio.open(source) as src:
        dest=Path(tmp)/output.name
        opts=src.profile
        opts.update(count=4,dtype='uint8',nodata=None,photometric='RGB',predictor=2,compress='deflate')
        ns=np.deg2rad(-src.transform.e)*10512070.
        sample=src.read(1,out_shape=(max(1,src.height//12),max(1,src.width//12)))
        stops=np.nanpercentile(sample,[0,15,45,75,100])
        palette=np.array([[144,153,121],[157,165,133],[177,177,146],[194,188,160],[211,202,180]])
        count=0
        with rasterio.open(dest,'w',**opts) as ds:
            ds.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue,ColorInterp.alpha)
            for row in range(0,src.height,384):
                h=min(384,src.height-row)
                b=src.read(window=Window(-1,row-1,src.width+2,h+2),boundless=True,fill_value=np.nan)
                ground=b[0];dry=np.isfinite(ground);wet=np.isfinite(b[1,1:-1,1:-1])
                mask=dry[1:-1,1:-1]
                rgba=np.zeros((4,h,src.width),np.uint8)
                if mask.any():
                    yn,xn=distance_transform_edt(~dry,return_distances=False,return_indices=True)
                    terrain=ground[yn,xn]
                    lat=src.transform.f+src.transform.e*(row+.5+np.arange(h))
                    ew=np.deg2rad(src.transform.a)*10512070.*np.cos(np.deg2rad(lat))[:,None]
                    gy=3*(terrain[2:,1:-1]-terrain[:-2,1:-1])/(2*ns)
                    gx=3*(terrain[1:-1,2:]-terrain[1:-1,:-2])/(2*ew)
                    illumination=(.579228*gx-.579228*gy+.573576)/np.sqrt(1+gx*gx+gy*gy)
                    for i in range(3):
                        val=np.interp(terrain[1:-1,1:-1][mask],stops,palette[:,i])
                        rgba[i][mask]=np.clip(val*(1+.95*(illumination[mask]-.573576)),0,255).astype('u1')
                rgba[:3,wet]=np.array([92,157,180],dtype='u1')[:,None]
                rgba[3,mask|wet]=255
                count+=int((mask|wet).sum())
                ds.write(rgba,window=Window(0,row,src.width,h))
        assert count==checked['dry_verified']+checked['marine_stage_verified']
        with rasterio.open(dest) as check:
            assert check.count==4 and check.transform==src.transform and check.crs==src.crs
            assert check.colorinterp[-1]==ColorInterp.alpha
            pixels=0
            for _,win in check.block_windows(4):
                alpha=check.read(4,window=win)>0
                dry_or_wet=np.isfinite(src.read(window=win)).any(axis=0)
                np.testing.assert_array_equal(alpha,dry_or_wet)
                pixels+=int(alpha.sum())
            assert pixels==count
        if output.exists():assert file_identity(output)==file_identity(dest)
        else:os.replace(dest,output)
    write(args.out/'DISPLAY.json',dict(status='PASS',display=str(output),raw=str(source),display_identity=file_identity(output),
               source_identity=ident,valid_cells=count,vertical_exaggeration=3.,ground_colour_stops_m=list(stops)))


if __name__=='__main__':
    dispatch(main)
