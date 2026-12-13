"""Install the native 16/25 terrain, marine surface, drainage and shaded relief."""
import os
import tempfile
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from rasterio.transform import Affine

from world_model.evidence.nr34.export import SR
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
R=10512070.


def mosaic(path, affine, shape, tiles, shade=False, statistics=None):
    bands=4 if shade else 2
    tree=ET.Element('VRTDataset',rasterXSize=str(shape[1]),rasterYSize=str(shape[0]))
    ET.SubElement(tree,'SRS').text=SR
    ET.SubElement(tree,'GeoTransform').text=', '.join(map(str,affine.to_gdal()))
    descriptions=['Terrain elevation (m)','Marine water surface (m)']
    for band in range(bands):
        node=ET.SubElement(tree,'VRTRasterBand',dataType='Byte' if shade else 'Float64',band=str(band+1))
        if shade:
            ET.SubElement(node,'ColorInterp').text=['Red','Green','Blue','Alpha'][band]
        else:
            ET.SubElement(node,'NoDataValue').text='nan'
            ET.SubElement(node,'Description').text=descriptions[band]
            ET.SubElement(node,'UnitType').text='m'
            if statistics is not None:
                metadata=ET.SubElement(node,'Metadata')
                for key,value in statistics[band].items():
                    ET.SubElement(metadata,'MDI',key=key).text=str(value)
        for tile in tiles:
            source=ET.SubElement(node,'SimpleSource')
            ET.SubElement(source,'SourceFilename',relativeToVRT='1').text=tile['shade'] if shade else tile['name']
            ET.SubElement(source,'SourceBand').text=str(band+1)
            height,width=tile['shape']
            row,col=tile['offset']
            ET.SubElement(source,'SrcRect',xOff='0',yOff='0',xSize=str(width),ySize=str(height))
            ET.SubElement(source,'DstRect',xOff=str(col),yOff=str(row),xSize=str(width),ySize=str(height))
    ET.ElementTree(tree).write(path,encoding='utf-8',xml_declaration=True)


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[1530,1411,2042,2505],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    selection=load_json(HERE/'SELECTED_SURFACE.json')
    assert selection['physical_and_native_shape_checks_passed'] is True
    assert selection['author_acceptance'] is False
    final=load_json(HERE/selection['finished_report'])
    plan=load_json(HERE.parent/'lm37/plan_r2/out/PLAN.json')
    assert final['plan']==plan['geography_identity']
    assert file_identity(store/plan['geography'])==plan['geography_identity']
    assert file_identity(store/final['restart'])==final['identity']
    with np.load(store/final['restart']) as file:
        p=file['coords'];z=file['height'];codes=file['codes'];wet=file['wet']
        signed=file['signed'];stamp=file['source_stamp'];h,w=map(int,file['subdivision'])
        latitude,longitude,south,east=map(float,file['transform'])
    lo=p.min(axis=0);hi=p.max(axis=0)+1
    declared.require_inside('lp',[*lo.tolist(),*hi.tolist()],root=root)
    dx=east/w;dy=-south/h;division=np.array([h,w])
    affine=Affine(dx,0,longitude+(lo[1]-.5)*east,0,-dy,latitude+(lo[0]-.5)*south)
    shape=(hi-lo)*division
    index={tuple(q):i for i,q in enumerate(p)}
    gy=np.empty_like(z);gx=np.empty_like(z)
    ns=R*np.radians(dy)
    for k,q in enumerate(p):
        padded=np.pad(z[k],1,mode='edge')
        for shift,side in [((-1,0),'north'),((1,0),'south'),((0,-1),'west'),((0,1),'east')]:
            neighbor=index.get(tuple(q+shift))
            if neighbor is None:
                continue
            if side=='north':padded[0,1:-1]=z[neighbor,-1,:]
            elif side=='south':padded[-1,1:-1]=z[neighbor,0,:]
            elif side=='west':padded[1:-1,0]=z[neighbor,:,-1]
            else:padded[1:-1,-1]=z[neighbor,:,0]
        ew=R*np.radians(dx)*np.cos(np.radians(latitude+q[0]*south))
        north,easting=np.gradient(padded,ns,ew)
        gy[k]=north[1:-1,1:-1];gx[k]=easting[1:-1,1:-1]
    counts=defaultdict(int);areas=defaultdict(float)
    signed_samples=0;signed_area=0.;core_samples=0
    for k,q in enumerate(p):
        upper=latitude+(q[0]-.5)*south-np.arange(h)*dy
        row_area=R*R*np.radians(dx)*(np.sin(np.radians(upper))-np.sin(np.radians(upper-dy)))*1.e-6
        dry=~wet[k];name=f'{q[0]//96}/{q[1]//96}'
        n=int(dry.sum());a=float(np.sum(row_area[:,None]*dry))
        counts[name]+=n;areas[name]+=a
        if signed[k]:signed_samples+=n;signed_area+=a
        if stamp[k]:core_samples+=n
    prefix=f'terrain/lone-mountain/16-25-ls45-{final["key"]}/'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        temp=Path(folder);files={};tiles=[]
        def add(relative,path):
            files[relative]=(path,file_identity(path))
        for group in np.unique(p//18,axis=0):
            chosen=np.flatnonzero(np.all(p//18==group,axis=1))
            top=p[chosen].min(axis=0);bottom=p[chosen].max(axis=0)+1
            size=(bottom-top)*division;offset=(top-lo)*division
            image=np.full((2,*size),np.nan)
            rgb=np.zeros((4,*size),np.uint8)
            for k in chosen:
                y,x=(p[k]-top)*division;slab=np.s_[y:y+h,x:x+w]
                image[0][slab]=np.where(wet[k],np.nan,z[k])
                image[1][slab]=np.where(wet[k],0.,np.nan)
                light=np.clip((.66-.51*gx[k]+.55*gy[k])/np.sqrt(1+gx[k]**2+gy[k]**2),.1,1.)
                fraction=np.clip(z[k]/plan['seat']['effective_core_target_m'],0.,1.)
                for band,(base,high) in enumerate(zip([142,158,113],[201,186,154])):
                    color=np.clip((base+(high-base)*fraction)*(.44+.86*light),0,255).astype('uint8')
                    color[wet[k]]=[76,133,153][band]
                    rgb[band][slab]=color
                rgb[3][slab]=255
            name=f'ground-{group[0]}-{group[1]}.tif'
            shade=f'relief-{group[0]}-{group[1]}.tif'
            transform=affine*Affine.translation(*offset[::-1])
            numeric=temp/name;color_file=temp/shade
            with rasterio.open(numeric,'w',driver='GTiff',count=2,dtype='float64',height=size[0],width=size[1],
                 transform=transform,crs=SR,nodata=np.nan,tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3) as ds:
                ds.write(image);ds.set_band_description(1,'Terrain elevation (m)');ds.set_band_description(2,'Marine water surface (m)')
                ds.set_band_unit(1,'m');ds.set_band_unit(2,'m')
                ds.update_tags(vertical_datum='Cearoi mean sea level',sea_bed_owner='Coastal bathymetry production',
                               source_restart=final['restart'],ruled_block='16/25')
            with rasterio.open(color_file,'w',driver='GTiff',count=4,dtype='uint8',height=size[0],width=size[1],
                 transform=transform,crs=SR,tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=2,photometric='RGB') as ds:
                ds.write(rgb);ds.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue,ColorInterp.alpha)
                ds.update_tags(numeric_source=name,vertical_exaggeration='1',source_restart=final['restart'])
            add(prefix+name,numeric);add(prefix+shade,color_file)
            tiles.append(dict(name=name,shade=shade,offset=offset.tolist(),shape=size.tolist(),native_top=top.tolist(),native_bottom=bottom.tolist()))
        view=temp/'16-25-mountain-to-coast-50m.vrt'
        shaded=temp/'16-25-shaded-relief-50m.vrt'
        values=z[~wet]
        stats=[dict(STATISTICS_MINIMUM=float(values.min()),STATISTICS_MAXIMUM=float(values.max()),
                    STATISTICS_MEAN=float(values.mean()),STATISTICS_STDDEV=float(values.std()),
                    STATISTICS_SKIPFACTORX=1,STATISTICS_SKIPFACTORY=1),
               dict(STATISTICS_MINIMUM=0,STATISTICS_MAXIMUM=0,STATISTICS_MEAN=0,STATISTICS_STDDEV=0,
                    STATISTICS_SKIPFACTORX=1,STATISTICS_SKIPFACTORY=1)]
        del values
        mosaic(view,affine,shape,tiles,statistics=stats);mosaic(shaded,affine,shape,tiles,shade=True)
        add(prefix+view.name,view);add(prefix+shaded.name,shaded)
        graph=temp/'receivers.npz'
        np.savez_compressed(graph,coords=p,codes=codes,wet=wet,moves=np.array([[0,0],[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]],np.int8))
        graph_name=f'drainage/lone-mountain/16-25-ls45-{final["key"]}/receivers.npz'
        add(graph_name,graph)
        blocks={b:dict(samples=counts[b],area_km2=areas[b]) for b in counts}
        info=dict(vrt=prefix+view.name,shaded=prefix+shaded.name,tiles_info=tiles,native_box=[*lo.tolist(),*hi.tolist()],
            subdivision=[h,w],raw_restart=final['restart'],raw_restart_identity=final['identity'],physical_blocks=blocks,
            dry_samples=sum(counts.values()),dry_area_km2=sum(areas.values()),signed_dry_samples=signed_samples,
            signed_dry_area_km2=signed_area,original_core_samples=core_samples,shore=final['shore'],
            summit_native=final['summit_native'],summit_effective_m=plan['seat']['effective_core_target_m'],
            registry=declared.record()['registry_sha256'],maximum_cell_m=final['maximum_cell_m'],
            outlet_controls=final['drainage'],native_shape_readback=file_identity(HERE/selection['physical_evidence']),
            author_acceptance=False)
        geometry=temp/'geometry.json';write(geometry,info)
        geometry_name=f'restart/lone-mountain/16-25-ls45-{final["key"]}/geometry.json'
        add(geometry_name,geometry)
        receipt=publish(store,'lone-mountain-16-25-ls45-gis-'+final['key'],files,info,policy,temp)
        assert all(file_identity(store/name)==identity for name,(_,identity) in files.items())
    write(args.out/'PUBLISHED.json',dict(status='PASS',release=receipt,geometry=geometry_name,drainage=graph_name,**info))

if __name__=='__main__':dispatch(main)
