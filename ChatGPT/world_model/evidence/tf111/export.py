"""Export actual elevations and read them back. Diagnostic, not production."""
import csv,json,shutil
from pathlib import Path
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import from_origin
from rasterio.enums import Resampling
from PIL import Image,ImageDraw,ImageFont
from world_model.evidence.tf111.view import shade
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=Path('F:/LP-terrain/ChatGPT/world_model/evidence/tf111/continuous_r5/out')
    manifest=json.loads((source/'TERRAIN.json').read_bytes());pin=lambda p:dict(path=str(p),**file_identity(p))
    largest=max(r['core_half_m'] for r in manifest['records'])
    records=[r for r in manifest['records'] if r['core_half_m']==largest]
    crs=CRS.from_wkt('LOCAL_CS["LP family comparison synthetic local grid",LOCAL_DATUM["Synthetic local datum",32767],UNIT["metre",1],AXIS["Easting",EAST],AXIS["Northing",NORTH]]')
    outputs=[];images=[]
    for record in records:
        family=record['family'];folder=a.out/family;folder.mkdir()
        with np.load(record['file']['path']) as data:
            z=data['height_m'];axis=data['axis_m'];fixed=data['fixed'];expected=data['fixed_height_m']
            before=data['formed_m'];valley=data['valley'];receiver=data['raw_receiver']
            crop=np.abs(axis)<=largest;core=z[np.ix_(crop,crop)]
        tx=from_origin(axis[0]-25.,axis[-1]+25.,50.,50.)
        dem=folder/'ELEVATION-50M.tif';rgb=folder/'RELIEF-50M.tif'
        with rasterio.open(dem,'w',driver='GTiff',width=z.shape[1],height=z.shape[0],count=1,
            dtype='float64',transform=tx,crs=crs,nodata=-9999.,tiled=True,compress='deflate',predictor=3) as ds:
            ds.write(z[::-1],1);ds.set_band_description(1,'Actual constructed elevation in metres')
            ds.set_band_unit(1,'m');ds.update_tags(1,STATISTICS_MINIMUM=str(z.min()),STATISTICS_MAXIMUM=str(z.max()),
                STATISTICS_MEAN=str(z.mean()),STATISTICS_STDDEV=str(z.std()),STATISTICS_VALID_PERCENT='100')
            ds.update_tags(SOURCE_SHA256=record['file']['sha256'],MORPHOLOGY_STATE='development held for comparison',
                LP_SITE_BINDING='none; synthetic local terrain example',HORIZONTAL_SPACING_M='50',VERTICAL_UNIT='m')
            ds.build_overviews([2,4,8],Resampling.average)
        with rasterio.open(dem) as ds:
            np.testing.assert_array_equal(ds.read(1)[::-1],z)
            assert ds.res==(50.,50.) and ds.count==1 and ds.dtypes==('float64',)
        colors=shade(z)
        with rasterio.open(rgb,'w',driver='GTiff',width=z.shape[1],height=z.shape[0],count=3,
            dtype='uint8',transform=tx,crs=crs,tiled=True,compress='deflate',photometric='RGB') as ds:
            ds.write(np.moveaxis(colors,2,0));ds.update_tags(RELIEF='Physical F3 lighting; no vertical exaggeration',
                SOURCE_ELEVATION_SHA256=file_identity(dem)['sha256'])
            ds.build_overviews([2,4,8],Resampling.average)
        np.testing.assert_array_equal(z[fixed],expected[fixed])
        cuts=z-before
        outputs.append(dict(family=family,source=record['file'],elevation=pin(dem),shaded_relief=pin(rgb),
            actual_native_cells=z.size,core_native_cells=core.size,native_spacing_m=50,
            elevation_readback_bit_exact=True,control_heights_exact=True,
            final_hollow_lift_m=float(cuts.max()),changed_floor_cells=int(np.count_nonzero(cuts[valley]>1e-9)),
            terrain_quality=dict(schema='terrain-quality-state-v1',origins=[dict(run_id='tf111/continuous_r5',
                sha256=record['file']['sha256'])],morphology_state='development'),production_use_allowed=False))
        images.append((family,shade(core)))
    # This is an evidence comparison, not an author acceptance or production
    # approval plate. Reference use is visual and source scopes remain intact.
    canvas=Image.new('RGB',(1800,2700),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    draw.text((20,10),'THREE ACTUAL 50 m TERRAIN DEMs | diagnostic comparison | production held',font=font,fill='black')
    draw.text((20,49),'25.6 km core views. Local synthetic coordinates. Same physical light. All displayed relief comes from saved elevations.',font=small,fill='black')
    for i,(family,colors) in enumerate(images):
        x=20+i*595
        draw.text((x,90),family.replace('_',' '),font=font,fill='black')
        pic=Image.fromarray(colors).resize((570,570),Image.Resampling.NEAREST);canvas.paste(pic,(x,128))
        draw.line((x+15,674,x+15+570*2000/(2*largest),674),fill='black',width=4)
        draw.text((x+15,644),'2 km',font=small,fill='black')
        draw.text((x,714),'Native elevation + ready RGB relief TIFF',font=small,fill='black')
    f3=a.root/'ChatGPT/world_model/evidence/fv32/map_r3/out/F3-fork-v5-shaded-relief.png'
    original=Image.open(f3).convert('RGB');original.thumbnail((690,610))
    draw.text((20,780),'Approved F3 relief benchmark',font=font,fill='black');canvas.paste(original,(20,824))
    draw.text((760,780),'Boulder County reference terrain',font=font,fill='black')
    boulder=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ar108/source_r1/out/eldorado/TERRAIN-50M.tif')
    with rasterio.open(boulder) as ds:
        ref=ds.read(1);refaxis=ds.transform
        # Physical slopes, same light as the candidates. A palette datum shift
        # only aligns colors; source elevations are not altered or transferred.
        rgb_ref=shade(ref[::-1]-float(np.percentile(ref,2))+110.)
    refpic=Image.fromarray(rgb_ref);refpic.thumbnail((1000,650))
    scale=min(1000/ref.shape[1],650/ref.shape[0])
    refpic=refpic.resize((round(ref.shape[1]*scale),round(ref.shape[0]*scale)),Image.Resampling.NEAREST)
    canvas.paste(refpic,(760,824))
    draw.text((760,824+refpic.height+15),'Walker Ranch / Eldorado Canyon / South Boulder foreland',font=small,fill='black')
    draw.text((760,824+refpic.height+45),'USGS ground, area-averaged50m; source window12.25 x7.75km',font=small,fill='black')
    draw.text((20,1500),'What remains to assess',font=font,fill='black')
    notes=['Compare floors, both walls, dividing ridges, subsidiary valleys and receiving plains together.',
        'These are actual elevation grids with saved elevation and runoff arrays. They are not target fields.',
        'Shared synthetic courses isolate terrain-family differences; they do not bind any LP place.',
        'Surface detail alone does not establish F3 realism. Broad topology and naturalness remain under review.',
        'No new terrain has author acceptance. The agreed quality gate still precedes production expansion.']
    for i,note in enumerate(notes):draw.text((20,1550+i*39),note,font=small,fill='black')
    draw.text((20,1750),'Candidate locator: local X/Y +/-12800m. Boulder:39.897-39.966N,105.355-105.212W.',font=small,fill='black')
    # Remove unused canvas space, retaining readable captions.
    canvas.crop((0,0,1800,1785)).save(a.out/'THREE-FAMILY-COMPARISON.png')
    readme='''# Open the actual comparison terrain in ArcGIS Pro

Each family folder contains ELEVATION-50M.tif (one float64 elevation band in metres) and RELIEF-50M.tif (ready RGB shaded relief generated from that elevation). Add RELIEF-50M.tif for immediate inspection, then ELEVATION-50M.tif for profiles or a scene elevation source. Statistics and overviews are already stored. The exported base elevations reproduce the saved constructor arrays exactly.

Use a new blank map and remove the Earth basemap. These are synthetic local comparison neighborhoods, not LP site coordinates. Keep their local metre coordinate system. Zoom to the layer. The full rasters include a3.2km context margin outside the25.6km pictured core. Heights use a synthetic metre datum. Do not add these into the current LP production mosaic.

THREE-FAMILY-COMPARISON.png places the actual elevation-derived views alongside approved F3 and the author's Boulder reference. Source form, coordinate locators, scales and quality state are recorded in EXPORT.json and the source TERRAIN.json. This package is diagnostic: export and software passes do not establish F3 appearance or author acceptance.
'''
    (a.out/'README.md').write_text(readme,encoding='utf-8')
    (a.out/'EXPORT.json').write_text(json.dumps(dict(status='ACTUAL_NATIVE_COMPARISON_TERRAIN',outputs=outputs,
        actual_DEMs=True,reference_F3=pin(f3),reference_boulder=pin(boulder),
        comparison=pin(a.out/'THREE-FAMILY-COMPARISON.png'),
        F3_qualified=False,production_expansion_held=True,author_acceptance=False,
        no_LP_site_bindings=True,source_height_transfer=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
