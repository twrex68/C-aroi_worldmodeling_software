"""Add the verified o881 and o928 charts to the frozen 712-square northern assembly."""
import hashlib
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import rasterio

from world_model.evidence.fm39.assemble import (FRAME, NO, POLICY, STORE, NativeTransform, declared,
    dispatch, file_identity, load_json, paired_proxy, place, publish, readback, relief, save, signed, window)

HERE=Path(__file__).resolve().parent
INPUTS={'o881':'fit_r3','o928':'fit_r1'}


def intersect(a,b):
    left,bottom,right,top=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])
    return (left,bottom,right,top) if left<right and bottom<top else None


def branch_layer(name, fit, proof, workspace, base, queue, document):
    source=fit['files']['640']['terrain']
    identity=signed(source,fit['release'])
    masks_path=fit['files']['640']['ownership']
    signed(masks_path,fit['release'])
    layer=workspace/f'{name}-mask.vrt'
    with rasterio.open(STORE/source) as staging, np.load(STORE/masks_path) as masks:
        position=window(base,staging.bounds)
        parent=base.read(window=position)
        data=staging.read()
        published=data[0]!=NO
        assert int(published.sum())==proof['checks']['640']['valid_elevations']
        np.testing.assert_array_equal(parent[:,masks['fixed']],data[:,masks['fixed']])
        checked=[]
        for tile in queue['completed']:
            extent=tile.get('bounds')
            if extent is None:
                with rasterio.open(STORE/tile['terrain']) as original:
                    assert original.crs==staging.crs
                    extent=original.bounds
            crossing=intersect(staging.bounds,extent)
            if crossing is None:
                continue
            raw=staging.read(window=window(staging,crossing))
            existing=base.read(window=window(base,crossing))
            common=(raw[0]!=NO)&(existing[0]!=NO)
            np.testing.assert_array_equal(raw[:,common],existing[:,common])
            checked.append(dict(tile=tile['tile'],exact_pairs=int(common.sum())))
        paired_proxy(layer,STORE/source,staging)
        region=[]
        for i,band in enumerate(document.findall('VRTRasterBand'),1):
            number=len(band.findall('ComplexSource'))
            place(band,layer,staging,i,base.transform,('UseMaskBand','true'))
            region.append(band.findall('ComplexSource')[number].find('SourceFilename'))
        preserved=masks['fixed'].copy()
        return dict(path=layer, links=region, source=source, release=fit['release'], identity=identity,
            original=data, mask=published, inherited=parent, window=position, bounds=list(staging.bounds),
            exact_prior=int(preserved.sum()), existing_checked_overlap=checked,
            former_gaps=fit['cells_missing_in_expanded_predecessor'])


def read_layer(merged, item, shade_path):
    local=merged.read(window=item['window'])
    mask=item['mask']
    np.testing.assert_array_equal(local[:,mask],item['original'][:,mask])
    np.testing.assert_array_equal(local[:,~mask],item['inherited'][:,~mask])
    rows,cols=np.asarray(item['former_gaps']).T
    assert np.all(local[0,rows,cols]<0.) and np.all(local[1,rows,cols]==0.)
    g=np.linspace(0,len(rows)-1,6,dtype=int)
    dry=np.argwhere(mask & (local[0]>75.) & (local[1]==NO))
    d=np.linspace(len(dry)//5,len(dry)*4//5,3,dtype=int)
    with rasterio.open(STORE/item['source']) as staged:
        colors=relief(shade_path,merged,staged)
    changed=mask & (item['inherited'][0]!=NO) & np.any(local!=item['inherited'],axis=0)
    return dict(source=item['source'],source_release=item['release'],source_identity=item['identity'],
        bounds=item['bounds'],overlay_valid=int(mask.sum()),passed_through=int((~mask).sum()),
        existing_unpinned_pairs_replaced=int(changed.sum()), exact_prior_fixed=item['exact_prior'],
        overlap_prior_checked_charts=item['existing_checked_overlap'], current_coast_context=colors,
        verified_gap_cells=len(rows), arcgis_probes=np.vstack((np.column_stack((rows[g],cols[g])),dry[d])).tolist())


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    registry=declared.record()['registry_sha256']
    before=load_json(HERE.parent/'fm39/assemble_r1/out/ASSEMBLY.json')
    assert before['status']=='PASS' and before['squares']==712 and before['registry']==registry
    signed(before['polar_vrt'],before['release'])
    signed(before['queue'],before['regional_release'])
    queue=load_json(STORE/before['queue'])
    current=load_json(HERE.parent/'fa34/check_r32/out/CHECK.json')
    assert current['release']==before['regional_release']
    proof=load_json(HERE.parent/'fd40/verify_r1/out/VERIFIED.json')
    assert proof['status']=='PASS'
    cases={}
    for name,run in INPUTS.items():
        source=load_json(HERE.parent/f'fd40/{run}/out/BUILT.json')
        approved=next(row for row in proof['results'] if row['branch']==source['branch'])
        assert approved['status']==source['status']=='PASS' and registry==source['registry']==approved['registry']
        assert approved['release']==source['release']
        declared.require_inside('lp',source['native_bounds'],root=root)
        cases[name]=(source,approved)
    k=hashlib.sha256((file_identity(STORE/before['polar_vrt'])['sha256']+''.join(
        signed(cases[n][0]['files']['640']['terrain'],cases[n][0]['release'])['sha256'] for n in cases)).encode()).hexdigest()[:12]
    tag=f'northern-712-three-branches-{k}'
    folder=f'terrain/fjords/v6/{tag}'
    signed_fc=load_json(HERE.parent/'fb37/mosaic_r2/out/MOSAIC.json')
    shelves=signed_fc['shelf_sources']['shelves']
    for path in shelves:
        signed(path,signed_fc['shelf_sources']['release'])
    o893=STORE/before['coast_terrain']
    signed(before['coast_terrain'],before['coast_source'])
    with tempfile.TemporaryDirectory(dir=args.work) as tmp, rasterio.open(STORE/before['polar_vrt']) as base:
        work=Path(tmp)
        doc=ET.parse(STORE/before['polar_vrt'])
        vfile=work/'LP-northern-fjords-50m.vrt'
        layers={n:branch_layer(n,*rec,work,base,queue,doc) for n,rec in cases.items()}
        assert intersect(layers['o881']['bounds'],layers['o928']['bounds']) is None
        doc.write(vfile,encoding='utf-8',xml_declaration=True)
        charts,payload={},{}
        with rasterio.open(vfile) as merged,rasterio.open(o893) as old_tile:
            old_bounds=window(merged,old_tile.bounds)
            np.testing.assert_array_equal(merged.read(window=old_bounds),base.read(window=old_bounds))
            for name,item in layers.items():
                assert intersect(item['bounds'],old_tile.bounds) is None
                shade=work/f'{name}-shade.tif'
                report=read_layer(merged,item,shade)
                report.update(proxy=f'{folder}/{name}-mask.vrt',relief=f'{folder}/LP-F2-{name}-shaded-relief.tif')
                charts[name]=report
                payload[report['proxy']]=(item['path'],file_identity(item['path']))
                payload[report['relief']]=(shade,file_identity(shade))
        choices=cases['o881'][1]['differing_cell_values']
        charts['o881']['crop_selection']=dict(width_cells=640,shoreline_is_selected_fit=True,
            author_acceptance=False, paired_differing_cells=choices)
        tf=NativeTransform.from_json(root/FRAME)
        exact=readback(vfile,current,Path(before['exact_F3']),before['valley_795'],before['trunk_763'],shelves,tf,[])
        for name,item in layers.items():
            for ref in item['links']:
                ref.text=str(STORE/charts[name]['proxy'])
        doc.write(vfile,encoding='utf-8',xml_declaration=True)
        prj=work/'projection.prj'
        prj.write_text(doc.find('SRS').text,encoding='utf-8')
        index=f'restart/fjords/v6/{tag}/installation.json'
        view=f'{folder}/LP-northern-fjords-50m.vrt'
        record=dict(status='PASS',registry=registry,squares=712,regional_release=before['regional_release'],
            earlier_assembly=before['release'],earlier_vrt=before['polar_vrt'],polar_vrt=view,branches=charts,
            exact_controls=exact,projection_display_name=before['projection_display_name'],installation=index)
        report=work/'installation.json'
        save(report,record)
        for name,path in ((view,vfile),(f'{folder}/Cearoi-LP-northern-Lambert.prj',prj),(index,report)):
            payload[name]=(path,file_identity(path))
        pub=publish(STORE,tag,payload,dict(registry=registry,installation=index,earlier=before['release']),
            load_json(POLICY),work)
        for name,(_,identity) in payload.items():
            assert file_identity(STORE/name)==identity
        with rasterio.open(STORE/view) as delivered:
            for item in layers.values():
                mask=item['mask']
                installed=delivered.read(window=item['window'])
                np.testing.assert_array_equal(installed[:,mask],item['original'][:,mask])
                np.testing.assert_array_equal(installed[:,~mask],item['inherited'][:,~mask])
        save(args.out/'ASSEMBLY.json',dict(**record,release=pub['manifest']))


if __name__=='__main__':
    dispatch(main)
