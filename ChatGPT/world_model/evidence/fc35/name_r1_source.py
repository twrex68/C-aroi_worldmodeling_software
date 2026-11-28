"""Give ArcGIS the native Lambert display name while preserving every projection parameter."""
import tempfile
import xml.etree.ElementTree as ET
from fjord_site import *
from rasterio.crs import CRS

NAME='Cearoi_LP_Northern_Lambert_Conformal_Conic'

def main(a):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    local=HERE/'install_r4/out/PUBLISHED.json';installed=load_json(local);src=STORE/installed['polar_vrt']
    signed=load_json(STORE/installed['release']);assert file_identity(src)==signed['files'][installed['polar_vrt']]
    tree=ET.parse(src);srs=tree.find('SRS');previous_wkt=srs.text
    assert previous_wkt.startswith('PROJCS["unknown",') and '10512070' in previous_wkt
    srs.text=previous_wkt.replace('PROJCS["unknown",','PROJCS["'+NAME+'",',1)
    assert CRS.from_wkt(srs.text)==CRS.from_wkt(previous_wkt)
    assert srs.text.replace(NAME,'unknown',1)==previous_wkt
    with tempfile.TemporaryDirectory(dir=a.work) as tmp:
        work=Path(tmp);view=work/'named.vrt';tree.write(view,encoding='utf-8',xml_declaration=True)
        iden=file_identity(view);key='northern-'+iden['sha256'][:14]
        path='terrain/fjords/v6/'+key+'/LP-northern-fjords-50m.vrt'
        prj='terrain/fjords/v6/'+key+'/Cearoi-LP-northern-Lambert.prj';crs=work/'projection.prj';crs.write_text(srs.text,encoding='utf-8')
        index='restart/fjords/v6/'+key+'/installation.json'
        with rasterio.open(view) as named,rasterio.open(src) as before,rasterio.open(STORE/installed['terrain']) as local_terrain,rasterio.open(load_json(APPROVED)['terrain']) as approved:
            assert named.transform==before.transform and named.crs==before.crs and named.shape==before.shape
            for site in (local_terrain,approved):
                bounds=check.northern_reader.positions(named,site)
                np.testing.assert_array_equal(named.read(window=bounds),before.read(window=bounds))
        record=dict(installed,polar_vrt=path,projection=prj,projection_display_name=NAME,numerical_installation=installed['installation'],
            numerical_release=installed['release'],original_vrt=installed['polar_vrt'],original_vrt_identity=file_identity(src))
        record.pop('release');record['installation']=index
        journal=work/'installation.json';save(journal,record)
        files={name:(p,file_identity(p)) for name,p in [(path,view),(prj,crs),(index,journal)]}
        release=publish(STORE,'cearoi-northern-arcgis-view-'+iden['sha256'][:14],files,dict(registry=installed['registry'],installation=index,numeric_source=installed['release']),load_json(POLICY),work)
        assert file_identity(STORE/path)==iden
    save(a.out/'PUBLISHED.json',dict(**record,release=release['manifest']))
if __name__=='__main__':dispatch(main)
