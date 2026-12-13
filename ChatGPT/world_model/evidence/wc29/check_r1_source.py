"""Check every final GIS pixel in the three relevant regions and the underlying original-vs-current source bindings."""
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json,os,traceback
import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from gis import HERE,KEY,PREFIX,VRT,BASE,INDEX,RELEASE,CTRL,PROFILE,original,save,parse

def run(out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path('F:/LP-terrain');receipt=load_json(store/f'releases/{RELEASE}.json')
    for k,v in receipt['files'].items():assert file_identity(store/k)==v
    current=load_json(store/INDEX)
    with np.load(store/current['immutable_source_profiles']) as z:
        old_xy=z['native_yx'];old_off=z['feature_offsets'];old_f=z['floor_m'];old_st=z['chainage_m'];old_first=z['source_start_m']
        old_width=z['width_m'];old_parent=z['parent_index'];old_ids=z['feature_id']
    with np.load(store/PROFILE) as z:patch={k:z[k] for k in z.files}
    authority=load_json(store/CTRL);slots=patch['feature_index'];off=patch['feature_offsets']
    lookup={int(k):i for i,k in enumerate(slots)};rebind={r['feature_index']:r for r in authority['rebind_features']}
    np.testing.assert_array_equal(patch['omit_slots'],authority['omit_slots'])
    assert len(slots)==56 and len(patch['omit_slots'])==109 and np.all(patch['root_index']==5218)
    err=0.;errxy=0.;zs=patch['floor_m'];xy=patch['native_yx'];stations=patch['chainage_m']
    for j,i in enumerate(slots):
        a,b=off[j:j+2];pa=int(patch['parent_index'][j]);orig=slice(old_off[i],old_off[i+1]);l=old_st[orig]
        assert patch['feature_id'][j]==old_ids[i] and np.isclose(stations[b-1],patch['full_length_m'][j])
        old_start=np.searchsorted(l,old_first[i]-.000001);new_start=np.searchsorted(stations[a:b],patch['source_start_m'][j]-.000001)
        np.testing.assert_array_equal(old_xy[orig][old_start:],xy[a+new_start:b])
        np.testing.assert_array_equal(old_width[orig][old_start:],patch['width_m'][a+new_start:b])
        if i in rebind:
            row=rebind[i];assert pa==row['receiver_feature_index'];k=old_off[pa]+row['final_profile_segment_index'];t=row['final_profile_segment_fraction']
            f=old_f[k]+t*(old_f[k+1]-old_f[k]);point=old_xy[k]+t*(old_xy[k+1]-old_xy[k])
        else:
            assert old_parent[i]==pa
            k=lookup[pa];ss=stations[off[k]:off[k+1]];station=patch['parent_station_m'][j];vv=xy[off[k]:off[k+1]]
            f=np.interp(station,ss,zs[off[k]:off[k+1]]);point=np.array([np.interp(station,ss,vv[:,k0]) for k0 in (0,1)])
        err=max(err,float(abs(zs[a]-f)));errxy=max(errxy,float(np.linalg.norm(point-xy[a])))
        np.testing.assert_allclose(zs[a:b],f+stations[a:b]*patch['grade_m_per_km'][j]/1000.,atol=1.e-9,rtol=0)
    assert err<1.e-8 and errxy<1.e-5
    original_doc=ET.parse(store/BASE);corrected_doc=ET.parse(store/VRT)
    assert original_doc.getroot().attrib==corrected_doc.getroot().attrib
    def geographic_sources(doc):
        return {(b.get('band'),s.find('DstRect').get('xOff'),s.find('DstRect').get('yOff')):ET.tostring(s)
            for b in doc.getroot().findall('VRTRasterBand') for s in b.findall('SimpleSource')}
    pre_geo=geographic_sources(original_doc);post_geo=geographic_sources(corrected_doc)
    assert pre_geo.keys()==post_geo.keys()
    links=sum(x!=post_geo[k] for k,x in pre_geo.items())
    assert links==2*len(current['regions'])
    observed=Counter();area=0.
    for row in current['regions']:
        oldpath=store/row['previous_tile'];newpath=store/row['replacement_tile']
        assert file_identity(oldpath)==row['previous_identity'] and file_identity(newpath)==row['replacement_identity']
        totals=Counter()
        with ZipFile(oldpath) as old,ZipFile(newpath) as new,rasterio.open(store/BASE) as basevrt,rasterio.open(store/VRT) as canonical:
            assert old.testzip() is None and new.testzip() is None
            gt=canonical.transform
            lly,llx=row['region'];c0=int(round((llx*4096*50-gt.c)/50));r0=int(round((-lly*4096*50-gt.f)/(-50)))
            old_blocks={tuple(rec) for rec in original.field(old,'blocks')};new_blocks={tuple(rec) for rec in original.field(new,'blocks')}
            def load(ar,bks,y,x):
                null=np.full((512,512),-9999,np.float32);owner=np.full((512,512),-1,np.int32);role=np.zeros((512,512),np.uint8)
                if (y,x) not in bks:return role,null,owner
                tag=f'{y}_{x}/';role=original.field(ar,tag+'role');wet=role==1
                null[wet]=original.field(ar,tag+'bed_m');owner[wet]=original.field(ar,tag+'feature')
                return role,null,owner
            for y in range(8):
                for x in range(8):
                    l,lz,lo=load(old,old_blocks,y,x);n,nz,no=load(new,new_blocks,y,x)
                    assert not np.isin(no,patch['omit_slots']).any()
                    win=Window(c0+512*x,r0+512*y,512,512);O=basevrt.read(window=win);N=canonical.read(window=win)
                    np.testing.assert_array_equal(O[0],lz);np.testing.assert_array_equal(N[0],nz)
                    oldwet=l==1;newwet=n==1
                    assert np.all(O[1,~oldwet]==-9999.) and np.all(N[1,~newwet]==-9999.)
                    assert np.all(N[0,newwet]<N[1,newwet])
                    same=oldwet&newwet
                    for k,v in [('added_wet',newwet&~oldwet),('removed_wet',oldwet&~newwet),('retained_bed_changed',same&(nz!=lz)),
                         ('retained_owner_changed',same&(lo!=no)),('retained_stage_changed',same&(O[1]!=N[1]))]:totals[k]+=int(v.sum())
        for k,v in totals.items():assert row['difference'][k]==v
        observed.update(totals)
    for k,v in observed.items():assert current['network']['cell_change_totals'][k]==v
    result=dict(status='PASS',canonical_vrt=VRT,index=INDEX,VRT_replaced_region_pixels_verified=len(current['regions'])*4096**2,
        unaffected_band_source_mappings_identical=len(pre_geo)-links,confirmed_omitted=109,corrected_width_profiles=56,new_orange_junctions=20,
        fork_bed_residual_m=err,fork_native_coordinate_residual=errxy,observed=dict(observed),wet_network=current['network']['new'],
        retained_source_and_release_sha256=receipt['files'][INDEX]['sha256'],registry=declared.record()['registry_sha256'])
    save(out/'CHECK.json',result)
if __name__=='__main__':
    a=parse()
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
