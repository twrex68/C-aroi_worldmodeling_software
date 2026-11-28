"""Add the independently checked o57 chart to the pinned 783-square northern map."""
import hashlib
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import rasterio

from world_model.evidence.fm42.assemble import (FRAME, NO, POLICY, STORE, NativeTransform, declared, dispatch,
    extents, file_identity, intersect, load_json, paired_proxy, place, publish, readback, relief, save, signed, window)

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    registry=declared.record()['registry_sha256']
    earlier=load_json(HERE.parent/'fm42/assemble_r2/out/ASSEMBLY.json')
    assert earlier['status']=='PASS' and earlier['squares']==783 and earlier['registry']==registry
    prior_id=signed(earlier['polar_vrt'],earlier['release'])
    current=load_json(HERE.parent/'fa34/check_r36/out/CHECK.json')
    assert current['plots']==783 and current['release']==earlier['regional_release'] and current['queue']==earlier['queue']
    signed(current['queue'],current['release'])
    signed(current['vrt'],current['release'])
    queue=load_json(STORE/current['queue'])
    previous=load_json(HERE.parent/'fm41/assemble_r2/out/ASSEMBLY.json')
    first=load_json(HERE.parent/'fm39/assemble_r1/out/ASSEMBLY.json')
    exact_bounds={'o893':first['coast_bounds'],'o2450':earlier['o2450_bounds'],
        **{name:item['bounds'] for name,item in previous['branches'].items()}}
    shelf_data=load_json(HERE.parent/'fb37/mosaic_r2/out/MOSAIC.json')['shelf_sources']
    for name in shelf_data['shelves']:
        signed(name,shelf_data['release'])
    build=load_json(HERE.parent/'fd42/fit_r1/out/BUILT.json')
    verified=load_json(HERE.parent/'fd42/verify_r1/out/VERIFIED.json')
    assert build['status']==verified['status']=='PASS' and build['branch']==verified['branch']=='LP_branch_o57'
    assert build['release']==verified['release'] and build['registry']==verified['registry']==registry
    declared.require_inside('lp',build['native_bounds'],root=root)
    tile=build['files']['800']
    tile_id=signed(tile['terrain'],build['release'])
    signed(tile['ownership'],build['release'])
    k=hashlib.sha256((prior_id['sha256']+tile_id['sha256']).encode()).hexdigest()[:12]
    tag=f'northern-783-five-branches-{k}'
    prefix=f'terrain/fjords/v6/{tag}'
    with (
        tempfile.TemporaryDirectory(dir=args.work) as tmp,
        rasterio.open(STORE/earlier['polar_vrt']) as backdrop,
        rasterio.open(STORE/tile['terrain']) as source,
        np.load(STORE/tile['ownership']) as controls,
    ):
        work=Path(tmp)
        overlap_old=[key for key,box in exact_bounds.items() if intersect(box,source.bounds)]
        overlap_regional=[key for key,box in extents(queue).items() if intersect(box,source.bounds)]
        assert not (overlap_old or overlap_regional),(overlap_old,overlap_regional)
        prior=window(backdrop,source.bounds)
        raw=source.read()
        valid=raw[0]!=NO
        assert valid.all() and int(valid.sum())==verified['checks']['800']['valid_elevations']
        fixed=controls['fixed']
        np.testing.assert_array_equal(backdrop.read(window=prior)[:,fixed],raw[:,fixed])
        mask=work/'o57-mask.vrt'
        paired_proxy(mask,STORE/tile['terrain'],source)
        xml=ET.parse(STORE/earlier['polar_vrt'])
        pointers=[]
        for i,band in enumerate(xml.findall('VRTRasterBand'),1):
            count=len(band.findall('ComplexSource'))
            place(band,mask,source,i,backdrop.transform,('UseMaskBand','true'))
            pointers.append(band.findall('ComplexSource')[count].find('SourceFilename'))
        output=work/'LP-northern-fjords-50m.vrt'
        xml.write(output,encoding='utf-8',xml_declaration=True)
        shade=work/'coast.tif'
        with rasterio.open(output) as current_view:
            assert current_view.transform==backdrop.transform and current_view.shape==backdrop.shape
            equal={}
            for name,box in exact_bounds.items():
                region=window(backdrop,box)
                previous_pair=backdrop.read(window=region)
                np.testing.assert_array_equal(current_view.read(window=region),previous_pair)
                equal[name]=previous_pair[0].size
            np.testing.assert_array_equal(current_view.read(window=prior),raw)
            colors=relief(shade,current_view,source)
        yy,xx=np.asarray(build['cells_missing_in_expanded_predecessor']).T
        assert np.all(raw[0,yy,xx]<0.) and np.all(raw[1,yy,xx]==0.)
        wet=np.linspace(0,len(yy)-1,6,dtype=int)
        dry=np.argwhere((raw[0]>75.)&(raw[1]==NO))
        points=np.vstack((np.column_stack((yy[wet],xx[wet])),dry[np.linspace(len(dry)//5,len(dry)*4//5,3,dtype=int)])).tolist()
        tf=NativeTransform.from_json(root/FRAME)
        exact=readback(output,current,Path(first['exact_F3']),first['valley_795'],first['trunk_763'],shelf_data['shelves'],tf,[])
        masked=f'{prefix}/o57-mask.vrt'
        for pointer in pointers:
            pointer.text=str(STORE/masked)
        xml.write(output,encoding='utf-8',xml_declaration=True)
        vif=f'{prefix}/LP-northern-fjords-50m.vrt'
        rent=f'{prefix}/LP-F1-o57-shaded-relief.tif'
        restart=f'restart/fjords/v6/{tag}/installation.json'
        projection=work/'projection.prj'
        projection.write_text(xml.find('SRS').text,encoding='utf-8')
        info=dict(status='PASS',registry=registry,squares=783,queue=current['queue'],regional_release=current['release'],
            previous_assembly=earlier['release'],polar_vrt=vif,mask=masked,relief=rent,installation=restart,
            source_o57=tile['terrain'],source_o57_release=build['release'],o57_bounds=list(source.bounds),
            o57_native_cells=int(valid.sum()),o57_fixed=int(fixed.sum()),o57_gaps=len(yy),o57_arcgis_probes=points,
            overlap_checked_regional=overlap_regional,overlap_checked_overlays=overlap_old,prior_overlays_exact=equal,
            exact_controls=exact,coast_context=colors,projection_display_name=earlier['projection_display_name'])
        journal=work/'installation.json'
        save(journal,info)
        payload={name:(path,file_identity(path)) for name,path in ((vif,output),(rent,shade),(masked,mask),
            (restart,journal),(f'{prefix}/Cearoi-LP-northern-Lambert.prj',projection))}
        published=publish(STORE,tag,payload,dict(registry=registry,installation=restart,regional=current['release'],
            prior=earlier['release'],new_overlay=build['release']),load_json(POLICY),work)
        for name,(_,identity) in payload.items():
            assert file_identity(STORE/name)==identity
        with rasterio.open(STORE/vif) as final:
            np.testing.assert_array_equal(final.read(window=prior),raw)
        save(args.out/'ASSEMBLY.json',dict(**info,release=published['manifest']))


if __name__=='__main__':
    dispatch(main)
