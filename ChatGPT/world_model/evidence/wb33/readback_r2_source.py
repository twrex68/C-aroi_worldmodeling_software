"""Trace individual terrain-to-water joins, install the banks and reopen their combined GIS terrain."""
import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
DIRECTIONS=((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1))
RADIUS=10512070.
SRS='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
from world_model.evidence.wa33.common import POLICY,dispatch,prior,write
WAT='northeastern-drawn-river/lake-to-estuary-v1'

HERE=Path(__file__).resolve().parent
WA='northeastern-lake-to-existing-estuary-50m-v1'
SUB='northeastern-drawn-river/river-banks-v1'


def make_vrt(path,shape,affine,base,items):
    root=ET.Element('VRTDataset',rasterXSize=str(shape[1]),rasterYSize=str(shape[0]))
    ET.SubElement(root,'SRS').text=SRS
    ET.SubElement(root,'GeoTransform').text=','.join(str(v) for v in affine.to_gdal())
    for number,title in ((1,'Terrain or bed elevation'),(2,'Water surface')):
        band=ET.SubElement(root,'VRTRasterBand',dataType='Float64',band=str(number))
        ET.SubElement(band,'Description').text=title
        ET.SubElement(band,'NoDataValue').text='nan'
        ET.SubElement(band,'UnitType').text='m'
        for name,offset,sz in [base]+(items if number==1 else []):
            field=ET.SubElement(band,'ComplexSource')
            ET.SubElement(field,'SourceFilename',relativeToVRT='1').text=name
            ET.SubElement(field,'SourceBand').text=str(number)
            ET.SubElement(field,'NODATA').text='nan'
            for tag,(dy,dx) in (('SrcRect',(0,0)),('DstRect',offset)):
                ET.SubElement(field,tag,xOff=str(dx),yOff=str(dy),xSize=str(sz[1]),ySize=str(sz[0]))
    ET.ElementTree(root).write(path,encoding='utf-8',xml_declaration=True)


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination']);policy=load_json(POLICY)
    src=sorted(p.parent for p in HERE.glob('banks_r*/out/BANKS.json'))[-1]
    info=load_json(src/'BANKS.json');bank=src/'BANKS.npz'
    if not bank.is_file():
        bank=store/f'restart/{SUB}/banks.npz'
    assert file_identity(bank)==info['packet']
    with np.load(bank) as f:
        pb=f['coords'];land=f['height'];sy,sx=f['native_subdivisions']
        lat,lon,dy,dx=[float(f[k]) for k in ('lat0','lon0','dlat','dlon')]
    waterfile=prior(store,WA,f'restart/{WAT}/terrain-controls.npz')
    with np.load(waterfile) as f:
        pw=f['coords'];water=f['water_m'];bed=f['bed_m']
    with np.load(HERE/'survey_r1/out/NATIVE.npz') as f:
        box=f['box'];eligible=f['eligible'];existing=f['existing']
        local=tuple((pb-box[:2]).T)
        assert np.all(eligible[local]) and not existing[local].any()
    pos=np.unique(np.vstack((pb,pw)),axis=0)
    ids={tuple(p):k for k,p in enumerate(pos)}
    bw=np.array([ids[tuple(p)] for p in pw]);bb=np.array([ids[tuple(p)] for p in pb])
    combined=np.full((len(pos),sy,sx),np.nan);combined[bw]=water
    wet=np.isfinite(combined);dry=np.isfinite(land)
    assert not np.any(wet[bb]&dry)
    for j,k in enumerate(bb):
        combined[k,dry[j]]=land[j,dry[j]]
    receiver=np.arange(combined.size,dtype='i4').reshape(combined.shape)
    yy,xx=np.indices((sy+2,sx+2))-1; by,bx=yy//sy,xx//sx
    y,x=yy%sy,xx%sx;codes=np.zeros_like(land,dtype='u1')
    divisions=np.array([sy,sx])
    for j,k in enumerate(bb):
        p=pb[j]
        touches=np.array([[ids.get((p[0]+a,p[1]+b),-1) for b in (-1,0,1)] for a in (-1,0,1)])
        t=touches[by+1,bx+1]
        local=np.where(t>=0,combined[t,y,x],np.nan)
        dst=(t*sy+y)*sx+x
        fall=np.zeros((sy,sx))
        dy_m=RADIUS*np.deg2rad(dy)
        dx_m=RADIUS*np.deg2rad(dx)*np.cos(np.deg2rad(lat-p[0]*sy*dy))
        for i,(a,b) in enumerate(DIRECTIONS,1):
            sl=np.s_[1+a:1+a+sy,1+b:1+b+sx]
            slope=(land[j]-local[sl])/np.hypot(a*dy_m,b*dx_m)
            lower=slope>fall
            if a and b:
                lower&=np.isfinite(local[1+a:1+a+sy,1:1+sx])&np.isfinite(local[1:1+sy,1+b:1+b+sx])
            receiver[k,lower]=dst[sl][lower];codes[j,lower]=i;fall[lower]=slope[lower]
        assert np.all(fall[dry[j]]>0), (p,np.sum(dry[j]&(fall==0)))
    next_cell=receiver.ravel(); wetflat=wet.ravel()
    ends=next_cell
    for _ in range(25):
        hop=ends[ends]
        if np.array_equal(hop,ends):break
        ends=hop
    dryid=(bb[:,None,None]*sy+np.arange(sy)[None,:,None])*sx+np.arange(sx)[None,None,:]
    locations=dryid[dry]
    ports=next_cell[locations];immediate=wetflat[ports]
    end=ends[locations]
    assert np.all(wetflat[end]) and np.all(combined.ravel()[end]>0.)
    # Native block corners agree on integer indices even when basin ownership changes at a seam.
    groups=pb//24;low=pos.min(axis=0);high=pos.max(axis=0)+1
    tr=Affine(dx,0.,lon+(low[1]*sx-sx/2)*dx,0.,-dy,lat-(low[0]*sy-sy/2)*dy)
    water_name=f'water/{WAT}/river.vrt';water_vrt=prior(store,WA,water_name)
    wateroff=(pw.min(axis=0)-low)*divisions
    bounds=(high-low)*divisions
    files={f'restart/{SUB}/banks.npz':bank};items=[]
    area_by_block={};counts={}
    lat_rows=lat-(pb[:,0,None]*sy+np.arange(sy)-sy//2)*dy
    area=(RADIUS/1000.)**2*np.deg2rad(dx)*(np.sin(np.deg2rad(lat_rows+dy/2))-np.sin(np.deg2rad(lat_rows-dy/2)))
    for by_,bx_ in np.unique(pb//96,axis=0):
        pick=((pb//96)==[by_,bx_]).all(axis=1);tag=f'{by_}/{bx_}'
        area_by_block[tag]=float((area[pick]*dry[pick].sum(axis=2)).sum())
        counts[tag]=int(dry[pick].sum())
    assert counts==info['samples_by_block']
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        work=Path(tmp)
        for gy,gx in np.unique(groups,axis=0):
            group=np.flatnonzero((groups==[gy,gx]).all(axis=1))
            pmin=pb[group].min(axis=0);pmax=pb[group].max(axis=0)+1
            shape=(pmax-pmin)*divisions;off=(pmin-low)*divisions
            arr=np.full(shape,np.nan)
            for j in group:
                a,b=(pb[j]-pmin)*divisions;arr[a:a+sy,b:b+sx]=land[j]
            name=f'tiles/{gy}-{gx}.tif';tif=work/name;tif.parent.mkdir(exist_ok=True)
            transform=tr*Affine.translation(int(off[1]),int(off[0]))
            with rasterio.open(tif,'w',height=int(shape[0]),width=int(shape[1]),count=1,driver='GTiff',
                    dtype='float64',nodata=np.nan,crs=SRS,transform=transform,tiled=True,blockxsize=128,blockysize=128,
                    compress='deflate',predictor=3) as dst:
                dst.write(arr,1);dst.set_band_description(1,'Dry river bank');dst.set_band_unit(1,'m')
            items.append((name,off.tolist(),shape.tolist()));files[f'terrain/{SUB}/{name}']=tif
        with rasterio.open(water_vrt) as ds:
            base=(f'../../../{water_name}',wateroff.tolist(),[ds.height,ds.width])
        name='river-and-banks.vrt';vrt=work/name
        make_vrt(vrt,bounds,tr,base,items);files[f'terrain/{SUB}/{name}']=vrt
        drainage=work/'bank-receivers.npz'
        np.savez_compressed(drainage,coords=pb,receiver_code=codes,dy_dx=np.array(DIRECTIONS),subdivisions=divisions)
        files[f'drainage/{SUB}/bank-receivers.npz']=drainage
        survey=HERE/'survey_r1/out/SURVEY.json'
        oldbank='terrain/24-74/inland-bank/LP_24-74_inland_bank_50m.tif'
        with rasterio.open(prior(store,'24-74-inland-bank-001',oldbank)) as ds:
            prior_data=ds.read();descriptions=list(ds.descriptions)
            valid_count=np.isfinite(prior_data).sum(axis=(1,2)).tolist()
        record=dict(land_points=len(locations),dry_area_km2=sum(area_by_block.values()),by_block_area_km2=area_by_block,
                    by_block_dry=counts,positive_water_outlet_stages_m=[float(combined.ravel()[end].min()),float(combined.ravel()[end].max())],
                    directly_crossing_dry_edges=int(immediate.sum()),distinct_immediate_receivers=int(np.unique(ports[immediate]).size),
                    all_dry_reach_installed_freshwater=True,water_to_sea_proof=file_identity(HERE.parent/'wa33/readback_r1/out/CHECK.json'),
                    banks=info,tiles=items,regional_survey=file_identity(survey),prior_bank=dict(path=oldbank,descriptions=descriptions,valid=valid_count))
        proof=work/'check.json';write(proof,record);files[f'restart/{SUB}/check.json']=proof
        rel=publish(store,'northeastern-river-dry-banks-v1',{n:(path,file_identity(path)) for n,path in files.items()},
                    dict(vrt=f'terrain/{SUB}/{name}',verified_land_samples=len(locations),by_block_dry=counts,
                         dry_area_km2=record['dry_area_km2'],by_block_area_km2=area_by_block,
                         receiving_water=water_name,dry_to_wet_edges=int(immediate.sum())),policy,work)
    # Verify the installation and all samples after publication. The VRT's transparent
    # dry tiles must preserve each wet bed and stage where both file envelopes coincide.
    with rasterio.open(store/f'terrain/{SUB}/{name}') as ds:
        assert ds.descriptions==('Terrain or bed elevation','Water surface')
        # Read disjoint tiles once, including every previously installed river block.
        for gy,gx in np.unique(pos//24,axis=0):
            group=np.flatnonzero(((pos//24)==[gy,gx]).all(axis=1))
            pmin=pos[group].min(axis=0);pmax=pos[group].max(axis=0)+1
            size=(pmax-pmin)*divisions;off=(pmin-low)*divisions
            sample=ds.read(window=Window(off[1],off[0],size[1],size[0]))
            ss=(2,int(size[0]),int(size[1]));expect=np.full(ss,np.nan)
            insideb=np.flatnonzero(((pb>=pmin)&(pb<pmax)).all(axis=1))
            insidew=np.flatnonzero(((pw>=pmin)&(pw<pmax)).all(axis=1))
            for j in insidew:
                i,k=(pw[j]-pmin)*divisions;expect[:,i:i+sy,k:k+sx]=[bed[j],water[j]]
            for j in insideb:
                i,k=(pb[j]-pmin)*divisions;dest=expect[0,i:i+sy,k:k+sx]
                use=np.isfinite(land[j]);assert np.isnan(dest[use]).all();dest[use]=land[j,use]
            np.testing.assert_equal(sample,expect)
    write(args.out/'CHECK.json',dict(status='PASS',release=rel,vrt=f'terrain/{SUB}/{name}',**record))


if __name__=='__main__':
    dispatch(main)
