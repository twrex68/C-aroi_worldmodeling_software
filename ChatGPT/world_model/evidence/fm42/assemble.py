"""Assemble the pinned 783-square source and the four checked northern shore charts."""
import hashlib
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import rasterio

from world_model.evidence.fm41.assemble import (FRAME, NO, POLICY, STORE, NativeTransform, declared, dispatch,
    file_identity, intersect, load_json, paired_proxy, place, publish, readback, relief, save, signed, window)

HERE=Path(__file__).resolve().parent


def extents(queue):
    bounds={}
    for record in queue['completed']:
        value=record.get('bounds')
        if value is None:
            with rasterio.open(STORE/record['terrain']) as tile:
                value=list(tile.bounds)
        bounds[tuple(record['tile'])]=value
    return bounds


def main(args):
    world=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=world)
    registry=declared.record()['registry_sha256']
    inputs=load_json(HERE/'INPUTS.json')
    current=load_json(HERE/inputs['checked_snapshot'])
    assert current['status']=='PASS' and current['all_tiles_verified'] and current['reference_verified']
    assert current['registry']==registry and current['plots']==inputs['checked_squares']==783
    assert current['release']==inputs['regional_release'] and current['plates']==[1,2,3,4,5]
    for path in (current['vrt'],current['queue']):
        signed(path,current['release'])
    current_rows=load_json(STORE/current['queue'])
    assert len(current_rows['completed'])==783
    prior=load_json(HERE.parent/'fm41/assemble_r2/out/ASSEMBLY.json')
    old=load_json(HERE.parent/'fm39/assemble_r1/out/ASSEMBLY.json')
    assert prior['earlier_assembly']==old['release'] and prior['registry']==old['registry']==registry
    old_id=signed(prior['polar_vrt'],prior['release'])
    signed(old['regional_proxy'],old['release'])
    signed(old['queue'],old['regional_release'])
    baseline=load_json(STORE/old['queue'])
    earlier={tuple(x['tile']):x['identity'] for x in baseline['completed']}
    added=[r for r in current_rows['completed'] if earlier.get(tuple(r['tile']))!=r['identity']]
    assert len(added)>=783-712
    chart=load_json(HERE/inputs['o2450_source'])
    examined=load_json(HERE/inputs['o2450_proof'])
    assert chart['status']==examined['status']=='PASS' and chart['branch']==examined['branch']=='LP_branch_o2450'
    assert examined['release']==chart['release'] and examined['registry']==chart['registry']==registry
    declared.require_inside('lp',chart['native_bounds'],root=world)
    spec=chart['files']['800']
    coast_id=signed(spec['terrain'],chart['release'])
    signed(spec['ownership'],chart['release'])
    mark=hashlib.sha256((old_id['sha256']+file_identity(STORE/current['vrt'])['sha256']+
        coast_id['sha256']).encode()).hexdigest()[:12]
    tag=f'northern-783-four-branches-{mark}'
    prefix=f'terrain/fjords/v6/{tag}'
    shelf_source=load_json(HERE.parent/'fb37/mosaic_r2/out/MOSAIC.json')['shelf_sources']
    for path in shelf_source['shelves']:
        signed(path,shelf_source['release'])
    branches={'o893':old['coast_bounds'],**{k:d['bounds'] for k,d in prior['branches'].items()}}
    known=extents(current_rows)
    with (
        tempfile.TemporaryDirectory(dir=args.work) as tmp,
        rasterio.open(STORE/prior['polar_vrt']) as parent,
        rasterio.open(STORE/spec['terrain']) as tile
    ):
        work=Path(tmp)
        o2450=list(tile.bounds)
        assert all(intersect(o2450,box) is None for box in branches.values())
        disjoint={name:[list(key) for key,value in known.items() if intersect(box,value)] for name,box in
            dict(**branches,o2450=o2450).items()}
        if any(disjoint.values()):
            save(args.out/'OVERLAP.json',dict(status='HOLD',queue=current['queue'],overlaps=disjoint))
            return
        regional=work/'regional-mask.vrt'
        proxy=ET.parse(STORE/old['regional_proxy'])
        urls=proxy.findall('.//SourceFilename')
        assert len(urls)==3
        for node in urls:
            assert Path(node.text)==STORE/old['regional_vrt']
            node.text=str(STORE/current['vrt'])
        proxy.write(regional,encoding='utf-8',xml_declaration=True)
        local_mask=work/'o2450-mask.vrt'
        paired_proxy(local_mask,STORE/spec['terrain'],tile)
        doc=ET.parse(STORE/prior['polar_vrt'])
        original_nodes=[n for n in doc.findall('.//SourceFilename') if Path(n.text)==STORE/old['regional_proxy']]
        assert len(original_nodes)==2
        for node in original_nodes:
            node.text=str(regional)
        overlays=[]
        for i,band in enumerate(doc.findall('VRTRasterBand'),1):
            number=len(band.findall('ComplexSource'))
            place(band,local_mask,tile,i,parent.transform,('UseMaskBand','true'))
            overlays.append(band.findall('ComplexSource')[number].find('SourceFilename'))
        vfile=work/'LP-northern-fjords-50m.vrt'
        doc.write(vfile,encoding='utf-8',xml_declaration=True)
        shade=work/'o2450-color.tif'
        records=[]
        with rasterio.open(vfile) as combined, np.load(STORE/spec['ownership']) as masks:
            assert combined.res==parent.res==(50.,50.) and combined.crs==parent.crs and combined.shape==parent.shape
            for name,box in branches.items():
                bounds=window(combined,box)
                first=parent.read(window=bounds)
                np.testing.assert_array_equal(combined.read(window=bounds),first)
                records.append(dict(branch=name,pairs_checked=first[0].size))
            pos=window(combined,tile.bounds)
            data=tile.read()
            valid=data[0]!=NO
            assert valid.all() and data[0].size==examined['checks']['800']['valid_elevations']
            np.testing.assert_array_equal(combined.read(window=pos),data)
            fixed=masks['fixed']
            fixed_count=int(fixed.sum())
            np.testing.assert_array_equal(parent.read(window=pos)[:,fixed],data[:,fixed])
            yy,xx=np.asarray(chart['cells_missing_in_expanded_predecessor']).T
            assert np.all(data[0,yy,xx]<0.) and np.all(data[1,yy,xx]==0.)
            mids=np.linspace(0,len(yy)-1,6,dtype=int)
            dry=np.argwhere((data[0]>75.)&(data[1]==NO))
            subs=np.linspace(len(dry)//5,len(dry)*4//5,3,dtype=int)
            probes=np.vstack((np.column_stack((yy[mids],xx[mids])),dry[subs])).tolist()
            context=relief(shade,combined,tile)
        tf=NativeTransform.from_json(world/FRAME)
        exact=readback(vfile,current,Path(old['exact_F3']),old['valley_795'],old['trunk_763'],shelf_source['shelves'],tf,added)
        # Store additional ArcGIS probes chosen from independently verified new squares.
        ordinary_probes={}
        for plate in (1,2,3,4,5):
            chosen=next(item for item in added if item['plate']==plate)
            with rasterio.open(STORE/chosen['terrain']) as src:
                sample=np.argwhere(src.read(1)!=NO)
                ordinary_probes[str(plate)]=dict(source=chosen['terrain'],rc=sample[len(sample)//2].tolist())
        regional_name=f'{prefix}/regional-mask.vrt'
        coast_name=f'{prefix}/o2450-mask.vrt'
        for node in original_nodes:
            node.text=str(STORE/regional_name)
        for node in overlays:
            node.text=str(STORE/coast_name)
        doc.write(vfile,encoding='utf-8',xml_declaration=True)
        pfile=work/'projection.prj'
        pfile.write_text(doc.find('SRS').text,encoding='utf-8')
        mosaic=f'{prefix}/LP-northern-fjords-50m.vrt'
        rgb=f'{prefix}/LP-F4-o2450-shaded-relief.tif'
        index=f'restart/fjords/v6/{tag}/installation.json'
        journal=work/'installation.json'
        info=dict(status='PASS',registry=registry,squares=783,queue=current['queue'],regional_release=current['release'],
            previous_assembly=prior['release'],source_2450=spec['terrain'],source_2450_release=chart['release'],
            native_2450_cells=int(valid.sum()),all_gaps_2450_recovered=len(yy),exact_fixed_2450=fixed_count,
            o2450_bounds=o2450,coast_context=context,o2450_arcgis_probes=probes,ordinary_arcgis_probes=ordinary_probes,
            overlap_with_checked=disjoint,other_branches=records,exact_controls=exact,polar_vrt=mosaic,relief=rgb,
            installation=index,projection_display_name=old['projection_display_name'])
        save(journal,info)
        assets={name:(path,file_identity(path)) for name,path in ((mosaic,vfile),(rgb,shade),
            (regional_name,regional),(coast_name,local_mask),(index,journal),(f'{prefix}/Cearoi-LP-northern-Lambert.prj',pfile))}
        receipt=publish(STORE,tag,assets,dict(registry=registry,installation=index,regional=current['release'],
            previously_assembled=prior['release'],new_overlay=chart['release']),load_json(POLICY),work)
        for name,(_,identity) in assets.items():
            assert file_identity(STORE/name)==identity
        with rasterio.open(STORE/mosaic) as final:
            np.testing.assert_array_equal(final.read(window=window(final,tile.bounds)),data)
        save(args.out/'ASSEMBLY.json',dict(**info,release=receipt['manifest']))


if __name__=='__main__':
    dispatch(main)
