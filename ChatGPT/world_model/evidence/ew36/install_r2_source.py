"""Publish the independently checked 24/74 western parcel, lower waterway and receiving coast."""
from pathlib import PurePosixPath
import posixpath
import xml.etree.ElementTree as ET
from context import *
from world_model.lp_production_store import publish
KEY='eastern-24-74-divergent-mouth-v1'
PREFIX='LP-24-74-marked-estuary'
def vrt(target,paths,shape,af,wkt):
    doc=ET.Element('VRTDataset',rasterXSize=str(shape[1]),rasterYSize=str(shape[0]))
    ET.SubElement(doc,'SRS').text=wkt;ET.SubElement(doc,'GeoTransform').text=','.join(str(v) for v in af.to_gdal())
    meta=ET.SubElement(doc,'Metadata');ET.SubElement(meta,'MDI',key='vertical_datum').text='Cearoi mean sea level'
    for i,text in enumerate(('Terrain or bed elevation','Water surface'),1):
        band=ET.SubElement(doc,'VRTRasterBand',dataType='Float64',band=str(i))
        ET.SubElement(band,'Description').text=text;ET.SubElement(band,'UnitType').text='m';ET.SubElement(band,'NoDataValue').text='nan'
        for relative,origin,shape1 in paths:
            ny,nx=shape1;grid=ET.SubElement(band,'ComplexSource');ET.SubElement(grid,'SourceFilename',relativeToVRT='1').text=relative;ET.SubElement(grid,'SourceBand').text=str(i);ET.SubElement(grid,'NODATA').text='nan'
            for name,ox,oy in [('SrcRect',0,0),('DstRect',origin[1],origin[0])]:
                ET.SubElement(grid,name,xOff=str(int(ox)),yOff=str(int(oy)),xSize=str(nx),ySize=str(ny))
    ET.ElementTree(doc).write(target,encoding='utf8',xml_declaration=True)

def main(a):
    site,fr,aff,bounds=context();src=sorted(HERE.glob('build_r*/out/BUILD.json'))[-1].parent;v=sorted(HERE.glob('verify_r*/out/CHECK.json'))[-1].parent
    q=load_json(v/'CHECK.json');assert q['status']=='PASS' and load_json(src/'BUILD.json')['chart']==q['chart']
    if q['verification']=='installed_reopen':
        path='restart/eastern-waterways/'+KEY+'/installed-readback.json';checked=path.rsplit('/',1)[0]+'/installation.json';release=STORE/'releases'/(KEY+'.json');ident=file_identity(v/'CHECK.json')
        a.work.mkdir(parents=True,exist_ok=True);receipt=publish(STORE,KEY+'-checked',{path:(v/'CHECK.json',ident)},dict(evidence=path,index=checked,prior_release=file_identity(release)),load_json(POLICY),a.work)
        assert file_identity(STORE/path)==ident;save(a.out/'CONFIRMED.json',dict(receipt=receipt,check=path,index=checked));return
    tdir=f'terrain/eastern-waterways/{KEY}/';ddir=f'drainage/eastern-waterways/{KEY}/';rdir=f'restart/eastern-waterways/{KEY}/';chart=tdir+PREFIX+'.tif';packet=rdir+'lower-reach-controls.npz';recv=ddir+'native-drainage.npz';mosaic=tdir+'LP-24-74-lower-river-and-coast.vrt'
    a.work.mkdir(parents=True,exist_ok=True);vpath=a.work/PurePosixPath(mosaic).name
    old=site['source']['terrain']
    with rasterio.open(STORE/old) as original,rasterio.open(src/(PREFIX+'.tif')) as river:
        off=(round((original.transform.f-river.transform.f)/river.transform.e),round((original.transform.c-river.transform.c)/river.transform.a))
        assert off[0]>=0 and off[1]>=0 and off[0]+original.height<=river.height and off[1]+original.width<=river.width
        vrt(vpath,[(PurePosixPath(chart).name,(0,0),river.shape),(posixpath.relpath(old,tdir),off,original.shape)],river.shape,river.transform,river.crs.to_wkt())
    summary=dict(terrain=chart,region_vrt=mosaic,source_coast=old,prior_coast_identity=q['source_coast'],restart=packet,drainage=recv,checked=rdir+'inspection.json',index=rdir+'installation.json',source_ref=OUTLETS,block='24/74',district='LP-E025',parcel_native_bbox=site['owner'],analysis=q['native'],separate_cargo=q['separate_four_lake_cargo'],registry=q['registry'])
    save(a.work/'installation.json',dict(summary,release='releases/'+KEY+'.json',native_chart_sha256=q['chart']['sha256'],images=['native-relief.png','native-coverage.png'],scope='Final reach and original shore of the second northeastern lake outlet and the entire previously reserved 24/74 parcel. Upstream numerical grade retained.'))
    mapping={chart:src/(PREFIX+'.tif'),packet:src/(PREFIX+'.npz'),recv:v/'native-drainage.npz',mosaic:vpath,summary['index']:a.work/'installation.json',summary['checked']:v/'CHECK.json',rdir+'construction.json':src/'BUILD.json',rdir+'native-relief.png':v/'native-relief.png',rdir+'native-coverage.png':src/'native-coverage.png'}
    for name in ('build.py','context.py','lower.py','surface.py','plain.py','referee.py','verify.py','checks.py','install.py'):
        mapping[rdir+'source/'+name]=HERE/name
    payload={key:(val,file_identity(val)) for key,val in mapping.items()}
    mf=publish(STORE,KEY,payload,summary,load_json(POLICY),a.work)
    assert all(file_identity(STORE/key)==ident for key,(_,ident) in payload.items())
    with rasterio.open(STORE/mosaic) as ds,rasterio.open(STORE/chart) as fresh,rasterio.open(STORE/old) as orig:
        for i in (1,2):
            actual=ds.read(i);base=fresh.read(i);slice_y=slice(off[0],off[0]+orig.height);slice_x=slice(off[1],off[1]+orig.width);base[slice_y,slice_x]=orig.read(i)
            assert np.array_equal(actual,base,equal_nan=True)
        assert ds.crs==fresh.crs==orig.crs and ds.units==fresh.units==('m','m')
    save(a.out/'INSTALLED.json',dict(receipt=mf,terrain=chart,vrt=mosaic,index=summary['index'],prior_coast=old,combined_reopen='physical arrays, CRS and metric units exact',file_count=len(payload)))
if __name__=='__main__':dispatch(main)
