"""Carry the independent R13 shelf/basin grids under the measured 50 m regional terrain."""
from pathlib import Path
import hashlib
import xml.etree.ElementTree as ET

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.shutil import copy as gdal_copy
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform_bounds
from regional_support import CHARTS
from fjord_site import STORE,NO,check,POLICY,publish,file_identity,load_json

def add(band,path,i,width,height,dstx,dsty,mode='SimpleSource',control=None):
    src=ET.SubElement(band,mode);ET.SubElement(src,'SourceFilename',relativeToVRT='0').text=str(path.resolve())
    ET.SubElement(src,'SourceBand').text=str(i)
    ET.SubElement(src,'SrcRect',xOff='0',yOff='0',xSize=str(width),ySize=str(height))
    ET.SubElement(src,'DstRect',xOff=str(dstx),yOff=str(dsty),xSize=str(width),ySize=str(height))
    if control:ET.SubElement(src,control[0]).text=control[1]

def auxiliaries(regional,work,registry):
    polar=STORE/regional['vrt'];inputs={};resources={}
    with rasterio.open(polar) as base:
        doc=ET.Element('VRTDataset',rasterXSize=str(base.width),rasterYSize=str(base.height))
        ET.SubElement(doc,'SRS').text=base.crs.to_wkt();ET.SubElement(doc,'GeoTransform').text=','.join(map(str,base.transform.to_gdal()))
        # A dry cell has a valid terrain sample and a NoData water surface.
        # Its data mask must cover BOTH bands so any coarser shelf water under it
        # cannot leak into the installed dry ground.
        for i in (1,2):
            b=ET.SubElement(doc,'VRTRasterBand',dataType='Float32',band=str(i))
            add(b,polar,i,base.width,base.height,0,0)
        mask=ET.SubElement(ET.SubElement(doc,'MaskBand'),'VRTRasterBand',dataType='Byte')
        add(mask,polar,'mask,1',base.width,base.height,0,0)
        proxy=work/'regional-mask.vrt';proxy.write_bytes(ET.tostring(doc,encoding='utf-8',xml_declaration=True));resources['regional-mask.vrt']=proxy
        for i,(signature,location) in enumerate(CHARTS,1):
            src=STORE/location;resolution=file_identity(src)
            assert resolution==load_json(STORE/signature)['files'][location]
            inputs[str(i)]=dict(source=location,identity=resolution,release=signature)
            with rasterio.open(src) as chart:
                xmin,ymin,xmax,ymax=transform_bounds(chart.crs,base.crs,*chart.bounds,densify_pts=41)
                x0=np.floor((xmin-base.transform.c)/50.)*50.+base.transform.c
                y0=base.transform.f-np.floor((base.transform.f-ymax)/50.)*50.
                size=[int(np.ceil((xmax-x0)/50)),int(np.ceil((y0-ymin)/50))]
                tf=from_origin(x0,y0,50.,50.)
                name=f'shelf-{i}.vrt';target=work/name
                with WarpedVRT(chart,crs=base.crs,transform=tf,width=size[0],height=size[1],src_nodata=NO,nodata=NO,
                               resampling=rasterio.enums.Resampling.nearest) as display:
                    gdal_copy(display,target,driver='VRT')
                tree=ET.parse(target);node=tree.find('.//SourceDataset');assert node is not None
                node.set('relativeToVRT','0');node.text=str(src.resolve());tree.write(target,encoding='utf-8',xml_declaration=True)
                resources[name]=target
    digest=hashlib.sha256(''.join(file_identity(p)['sha256'] for _,p in sorted(resources.items())).encode()).hexdigest()[:16]
    folder='terrain/fjords/v6/regional-support-'+digest
    paths={name:folder+'/'+name for name in resources}
    payload={paths[name]:(p,file_identity(p)) for name,p in resources.items()}
    receipt=publish(STORE,'northern-shelf-display-support-'+digest,payload,dict(registry=registry,source_charts=inputs,base=regional['vrt']),load_json(POLICY),work)
    return dict(proxy=paths['regional-mask.vrt'],shelves=[paths['shelf-1.vrt'],paths['shelf-2.vrt']],release=receipt['manifest'],sources=inputs)


def aligned_extent(base,shelves):
    boxes=[base.bounds]
    for loc in shelves:
        with rasterio.open(STORE/loc) as s:boxes.append(s.bounds)
    left=min(b.left for b in boxes);right=max(b.right for b in boxes)
    up=max(b.top for b in boxes);down=min(b.bottom for b in boxes)
    return from_origin(left,up,50.,50.),int(round((right-left)/50.)),int(round((up-down)/50.))

def place(band,path,dataset,i,tf,control):
    x=int(round((dataset.transform.c-tf.c)/50));y=int(round((tf.f-dataset.transform.f)/50))
    add(band,path,i,dataset.width,dataset.height,x,y,'ComplexSource' if control else 'SimpleSource',control)
