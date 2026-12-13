"""Verify every fine water cell drains, then install bounded GeoTIFF tiles and a seamless VRT."""
import os
import xml.etree.ElementTree as ET
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from common import HERE, POLICY, NET, OLD, SY, SX, dispatch, prior, write

RADIUS=10512070.
SRS='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
FOLDER='northeastern-drawn-river/lake-to-estuary-v1'
DIRECTIONS=((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1))


def route(stage,coord,sea,dy,dx):
    """Resolve D8 from actual GIS heights, permitting diagonals only between two wet side cells."""
    count,h,w=stage.shape
    locate={tuple(p):i for i,p in enumerate(coord)}
    rows,cols=np.indices((h+2,w+2))-1
    by,bx=rows//h,cols//w
    ly,lx=rows%h,cols%w
    codes=np.zeros(stage.shape,'u1')
    downstream=np.arange(stage.size,dtype=np.int32).reshape(stage.shape)
    for k,point in enumerate(coord):
        refs=np.full((3,3),-1,np.int32)
        for gy in range(-1,2):
            for gx in range(-1,2):
                refs[gy+1,gx+1]=locate.get((point[0]+gy,point[1]+gx),-1)
        block=refs[by+1,bx+1]
        window=np.where(block>=0,stage[block,ly,lx],np.nan)
        dest=(block*h+ly)*w+lx
        if sea[k]:
            assert np.all(stage[k]==0.)
            continue
        best=np.zeros((h,w))
        for n,(y,x) in enumerate(DIRECTIONS,1):
            sl=np.s_[1+y:1+y+h,1+x:1+x+w]
            grade=(stage[k]-window[sl])/np.hypot(dy*y,dx[k]*x)
            ok=grade>best
            if y and x:
                ok &= np.isfinite(window[1+y:1+y+h,1:1+w])&np.isfinite(window[1:1+h,1+x:1+x+w])
            codes[k,ok]=n
            downstream[k,ok]=dest[sl][ok]
            best[ok]=grade[ok]
        if np.any((best==0)&np.isfinite(stage[k])):
            raise ValueError(f'Freshwater local minimum in installed terrain at {point}')
    terminal=downstream.ravel()
    for _ in range(25):
        leap=terminal[terminal]
        if np.array_equal(leap,terminal):
            break
        terminal=leap
    wet=np.isfinite(stage).ravel()
    ends=terminal[wet]//(h*w)
    assert sea[ends].all()
    return codes,np.unique(ends).size


def simple_vrt(target,items,size,affine):
    doc=ET.Element('VRTDataset',rasterXSize=str(size[1]),rasterYSize=str(size[0]))
    ET.SubElement(doc,'SRS').text=SRS
    ET.SubElement(doc,'GeoTransform').text=','.join(str(a) for a in affine.to_gdal())
    metadata=ET.SubElement(doc,'Metadata')
    ET.SubElement(metadata,'MDI',key='vertical_datum').text='Cearoi mean sea level'
    for band,name in enumerate(('Riverbed elevation','Water surface'),1):
        root=ET.SubElement(doc,'VRTRasterBand',dataType='Float64',band=str(band))
        ET.SubElement(root,'Description').text=name
        ET.SubElement(root,'UnitType').text='m'
        ET.SubElement(root,'NoDataValue').text='nan'
        for file,off,shape in items:
            src=ET.SubElement(root,'SimpleSource')
            ET.SubElement(src,'SourceFilename',relativeToVRT='1').text=file
            ET.SubElement(src,'SourceBand').text=str(band)
            for tag,delta in (('SrcRect',(0,0)),('DstRect',off)):
                ET.SubElement(src,tag,xOff=str(delta[1]),yOff=str(delta[0]),xSize=str(shape[1]),ySize=str(shape[0]))
    ET.ElementTree(doc).write(target,encoding='utf-8',xml_declaration=True)


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    src=sorted(p.parent for p in HERE.glob('build_r*/out/BUILD.json'))[-1]
    info=load_json(src/'BUILD.json');packed=src/'CHANNEL.npz'
    if not packed.exists():
        packed=store/f'restart/{FOLDER}/terrain-controls.npz'
    assert info['file']==file_identity(packed)
    with np.load(packed) as f:
        p=f['coords']; stage=f['water_m']; bed=f['bed_m'];old=f['old_block'];sea=f['sea_block']
        lat=float(f['latitude_at_y0']);lon=float(f['longitude_at_x0']);dy=float(f['dlat_deg']);dx=float(f['dlon_deg'])
    assert np.array_equal(np.isfinite(stage),np.isfinite(bed))
    good=np.isfinite(stage)
    assert np.all(bed[good]<stage[good]);assert np.all(stage[~sea][good[~sea]]>0.)
    idx={tuple(x):i for i,x in enumerate(p)}
    with np.load(prior(store,'24-74-absolute-water-001',NET)) as srcnet:
        n=srcnet['native_yx'];receivers=srcnet['receiver_yx'];st=srcnet['water_surface_m']
    donor=np.array([idx[tuple(q)] for q in n]);recipient=np.array([idx[tuple(q)] for q in receivers])
    np.testing.assert_equal(stage[donor,SY//2,SX//2],st)
    assert np.all(stage[recipient,SY//2,SX//2]<st)
    bed_rise=bed[recipient,SY//2,SX//2]-bed[donor,SY//2,SX//2]
    assert np.max(bed_rise)<0., (float(bed_rise.max()),int(np.sum(bed_rise>=0)))
    with np.load(prior(store,'northeastern-river-24-74-estuary-v1',OLD)) as f:
        origin=f['native_origin_yx']*[SY,SX]+[f['fine_steps_y'][0],f['fine_steps_x'][0]]
        prior_stage=f['water_m'];prior_bed=f['bed_m']
        for k in np.flatnonzero(old):
            i,j=p[k]*[SY,SX]-origin-[SY//2,SX//2]
            np.testing.assert_equal(stage[k],prior_stage[i:i+SY,j:j+SX])
            np.testing.assert_equal(bed[k],prior_bed[i:i+SY,j:j+SX])
    lat_w=lat-(p[:,0]*SY)*dy
    dy_m=RADIUS*np.deg2rad(dy);dx_m=RADIUS*np.deg2rad(dx)*np.cos(np.deg2rad(lat_w))
    assert max(dx_m.max(),dy_m)<50.00001
    direction,ends=route(stage,p,sea,dy_m,dx_m)
    assert ends==12
    part=f'terrain-controls.npz';drain=args.work/'receivers.npz'
    np.savez_compressed(drain,coords=p,receiver_code=direction,dy_dx=np.array(DIRECTIONS),
                        zero_code='sea or NoData; use wet mask from raster',native_subdivisions=[SY,SX])
    files={f'drainage/{FOLDER}/receivers.npz':drain,f'restart/{FOLDER}/{part}':packed}
    low=p.min(axis=0);high=p.max(axis=0)+1
    tr=Affine(dx,0.,lon+(low[1]*SX-SX/2)*dx,0.,-dy,lat-(low[0]*SY-SY/2)*dy)
    shape=(high-low)*[SY,SX];tiles=[]
    groups=p//32
    for gy,gx in np.unique(groups,axis=0):
        ids=np.flatnonzero((groups==[gy,gx]).all(axis=1))
        lower=p[ids].min(axis=0);upper=p[ids].max(axis=0)+1
        ss=(upper-lower)*[SY,SX]; off=(lower-low)*[SY,SX]
        name=f'tiles/{gy}-{gx}.tif'
        path=args.work/name;path.parent.mkdir(parents=True,exist_ok=True)
        at=tr*Affine.translation(int(off[1]),int(off[0]))
        with rasterio.open(path,'w',driver='GTiff',height=int(ss[0]),width=int(ss[1]),count=2,dtype='float64',
                transform=at,crs=CRS.from_wkt(SRS),nodata=np.nan,tiled=True,blockxsize=128,blockysize=128,
                compress='deflate',predictor=3) as dst:
            for band,(data,title) in enumerate(((bed,'Riverbed elevation'),(stage,'Water surface')),1):
                arr=np.full(tuple(ss),np.nan)
                for k in ids:
                    i,j=(p[k]-lower)*[SY,SX]
                    arr[i:i+SY,j:j+SX]=data[k]
                dst.write(arr,band);dst.set_band_description(band,title);dst.set_band_unit(band,'m')
            dst.update_tags(vertical_datum='Cearoi mean sea level',registry_sha256=info['registry'])
        files[f'water/{FOLDER}/{name}']=path
        tiles.append((name,off.tolist(),ss.tolist()))
    vrt=args.work/'river.vrt';simple_vrt(vrt,tiles,shape,tr);files[f'water/{FOLDER}/river.vrt']=vrt
    lat_rows=lat-(p[:,0,None]*SY+np.arange(SY)-SY//2)*dy
    row_area=(RADIUS/1000.)**2*np.deg2rad(dx)*(np.sin(np.deg2rad(lat_rows+dy/2))-np.sin(np.deg2rad(lat_rows-dy/2)))
    area=row_area*good.sum(axis=2)
    cargo=prior(store,'cargo-round-trip-verified-v1','restart/inland/cargo-round-trip-verified-v1.json')
    cm=load_json(cargo)
    assert cm['route_min_depth_m']>=5. and cm['widest_required_vessel_m']==9.144 and cm['two_ship_clear_width_m']>79.5
    record=dict(build=info, native_controls=len(n),reached_sea_terminals=int(ends),immutable_estuary=int(good[old].sum()),
                native_bed_rises=int(np.sum(bed_rise>0)),largest_native_bed_rise_m=float(max(0,bed_rise.max())),
                metric_pitch_m=[float(dx_m.min()),float(dx_m.max()),float(dy_m)],all_wet_area_km2=float(area.sum()),
                new_wet_area_km2=float(area[~old].sum()),tile_count=len(tiles),tiles=tiles,
                cargo_reference=dict(sha256=file_identity(cargo)['sha256'],route_min_depth_m=cm['route_min_depth_m'],
                                    two_ship_clear_width_m=cm['two_ship_clear_width_m'],stations=cm['independently_checked_stations']),
                drainage='D8 from saved heights with wet diagonal sides. Each freshwater cell reaches the signed sea.',
                author_acceptance='D-126 is the target fidelity. This river has numerical and GIS verification.')
    proof=args.work/'verification.json';write(proof,record);files[f'restart/{FOLDER}/verification.json']=proof
    result=publish(store,'northeastern-lake-to-existing-estuary-50m-v1',
                   {k:(v,file_identity(v)) for k,v in files.items()},
                   dict(vrt=f'water/{FOLDER}/river.vrt',tiles=len(tiles),new_wet_area_km2=record['new_wet_area_km2'],
                        new_wet_samples=info['additional_wet'],marine_receivers=int(ends),native_controls=len(n)),policy,args.work)
    write(args.out/'PUBLISHED.json',dict(status='PASS',release=result,**record))


def export_in_scratch(args):
    with TemporaryDirectory(dir=args.work) as scratch:
        args.work=Path(scratch)
        main(args)


if __name__=='__main__':
    dispatch(export_in_scratch)
