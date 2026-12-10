"""Read actual NPS GeoPackage unit polygons. Both local windows are 10 km wide."""
import hashlib,io,sqlite3,struct,zipfile,statistics
from pathlib import Path
from PIL import Image,ImageDraw
from world_model.safe_io import file_identity

def polygons(blob):
    flags=blob[3]
    start=8+8*(0,4,6,6,8)[(flags>>1)&7]
    f=io.BytesIO(blob[start:])
    def head(expected):
        endian='<' if f.read(1)==b'\x01' else '>'
        typ,n=struct.unpack(endian+'II',f.read(8))
        assert typ==expected
        return endian,n
    _,n=head(6)
    for _ in range(n):
        end,count=head(3)
        rings=[]
        for _ in range(count):
            size=struct.unpack(end+'I',f.read(4))[0]
            rings.append(list(struct.iter_unpack(end+'dd',f.read(size*16))))
        yield rings

def geology(archive,prefix):
    with zipfile.ZipFile(archive) as f:
        data=f.read(next(n for n in f.namelist() if n.endswith('.gpkg')))
    db=sqlite3.connect(':memory:')
    db.deserialize(data)
    table=prefix+'_Geologic_Units'
    bounds=db.execute('select min_x,min_y,max_x,max_y,srs_id from gpkg_contents where table_name=?',(table,)).fetchone()
    x,y,X,Y,srs=bounds
    assert srs==26912
    if None in (x,y,X,Y):
        x,y,X,Y=db.execute(f'select min(minx),min(miny),max(maxx),max(maxy) from rtree_{table}_Shape').fetchone()
    cx,cy=(x+X)/2,(y+Y)/2
    left,top=cx-5000,cy+5000
    size=320
    units=[r[0] for r in db.execute(f'select distinct Unit_Symbol from {table} order by Unit_Symbol')]
    rows=db.execute(f'select t.Unit_Symbol,t.Shape from {table} t join rtree_{table}_Shape r on t.OBJECTID=r.id where r.maxx>=? and r.minx<=? and r.maxy>=? and r.miny<=?',(left,left+10000,top-10000,top))
    img=Image.new('RGB',(size,size),'#eeeeea')
    for unit,blob in rows:
        rgb=hashlib.sha256(unit.encode()).digest()
        color=tuple(100+v%138 for v in rgb[:3])
        for rings in polygons(blob):
            mask=Image.new('L',img.size); draw=ImageDraw.Draw(mask)
            for i,ring in enumerate(rings):
                coords=[((a-left)*size/10000,(top-b)*size/10000) for a,b in ring]
                draw.polygon(coords,fill=0 if i else 255)
            img.paste(color,mask=mask)
    counts=dict((rgb,n) for n,rgb in img.getcolors(size*size))
    legend=[]
    for unit in units:
        rgb=tuple(100+v%138 for v in hashlib.sha256(unit.encode()).digest()[:3])
        if rgb in counts: legend.append((counts[rgb],unit,rgb))
    legend.sort(reverse=True)
    dips=[r[0] for r in db.execute(f"select Dip_Plunge from {prefix}_Geologic_Attitude_Observation_Localities where Feature_Type=? and Dip_Plunge between 0 and 90",('strike and dip of inclined beds',))]
    assert dips
    db.close()
    assert len(img.getcolors(size*size))>3
    return img,dict(archive=file_identity(archive),layer=table,srs=srs,
                    window_m=[left,top-10000,left+10000,top],dataset_unit_symbols=units,legend=legend[:3],inclined_bed_observations=len(dips),median_observed_dip_deg=statistics.median(dips))

