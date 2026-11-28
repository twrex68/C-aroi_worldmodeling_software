"""Install all checked local fjord packets over the pinned ordinary source."""
from collections import Counter
import hashlib
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import rasterio
from rasterio.transform import from_origin

from world_model.evidence.fm42.assemble import (FRAME, NO, POLICY, STORE, NativeTransform, declared, dispatch,
    extents, file_identity, intersect, load_json, paired_proxy, place, publish, readback, relief, save, signed, window)
from build import NATIVE
from fine import District

HERE=Path(__file__).resolve().parent
PLATES={'o25':1,'o556':2,'o3177':4,'o716':2,'o3516':5,'o2469':4}


def sources(report, root, registry):
    assert report['status']=='PASS' and len(report['results'])==6 and not report['builder_holds']
    rows={}
    for site in report['results']:
        name=site['branch'].split('_')[-1]
        assert name in PLATES and site['registry']==registry
        manifest=load_json(STORE/site['release'])
        receipt=manifest['summary']['construction']
        signed(receipt,site['release'])
        record=load_json(STORE/receipt)
        assert record['branch']==site['branch'] and record['registry']==registry
        declared.require_inside('lp',record['native_bounds'],root=root)
        arrays={}
        for width,files in record['files'].items():
            for path in files.values():
                signed(path,site['release'])
            with rasterio.open(STORE/files['terrain']) as tile:
                assert tile.res==(50.,50.) and tile.count==2 and tile.shape==(384,384)
                data=tile.read()
                data_mask=data[0]!=NO
                assert int(data_mask.sum())==site['checks'][width]['valid_elevations']
                valid_stage=data[1]!=NO
                assert np.all(data[1,valid_stage]==0.) and np.all(data[0,valid_stage]<0.)
                assert np.all(data[0,data_mask & ~valid_stage]>0.)
                yy,xx=np.asarray(record['cells_missing_in_expanded_predecessor']).T
                assert np.all(data_mask[yy,xx]) and len(yy)==site['checks'][width]['restored_count']
                arrays[width]=data
        a,b=arrays['640'],arrays['800']
        shared=(a[0]!=NO)&(b[0]!=NO)
        assert float(np.abs(a[0,shared]-b[0,shared]).max())==site['maximum_interfit_bed_difference_m']
        rows[name]=(record,site,b)
    return rows


def installation_checks(current, sites, earlier):
    regional=extents(current)
    all_charts=dict(earlier)
    for name,(record,_,_) in sites.items():
        with rasterio.open(STORE/record['files']['800']['terrain']) as tile:
            all_charts[name]=list(tile.bounds)
    names=list(all_charts)
    overlaps={}
    for i,name in enumerate(names):
        assert all(intersect(all_charts[name],all_charts[older]) is None for older in names[:i]),name
        crossings=[list(key) for key,value in regional.items() if intersect(value,all_charts[name])]
        if crossings:
            overlaps[name]=crossings
    return all_charts,overlaps


def residual_coverage(dataset, root, transform, queue, eligibility, resolved, auxiliary):
    deferred={tuple(row['tile']):row for row in queue['deferred']}
    screen={tuple(row['tile']):row['status'] for row in eligibility['sites']}
    with np.load(root/NATIVE) as native:
        outline=District(root,transform,native['cls'],native['lake_id'])
    unresolved=[]
    counts=Counter()
    for row in queue['remaining']:
        key=tuple(row['tile'])
        if row['branch'] in resolved or (key not in deferred and screen[key]=='Passes ordinary marine construction screen'):
            continue
        reason=deferred.get(key,{}).get('reason',screen[key])
        counts[reason]+=1
        x,y=key[1]*16000.,-key[0]*16000.
        affine=from_origin(x,y,50.,50.)
        footprint=(x,y-16000.,x+16000.,y)
        data=dataset.read(1,window=window(dataset,footprint))
        assert data.shape==(320,320),key
        land,district=outline.window(affine,data.shape)
        detailed=land & district
        missing=int((detailed & (data==NO)).sum())
        if missing:
            unresolved.append(dict(branch=row['branch'],tile=list(key),plate=row['plate'],
                missing_native_detailed_samples=missing,detail_mask_cells=int(detailed.sum()),classification=reason))
    unresolved.sort(key=lambda row:row['missing_native_detailed_samples'],reverse=True)
    unbound=[]
    for row in auxiliary:
        plate,cross,along=row['plate'],*row['tile']
        x,y=along*16000.,-cross*16000.
        data=dataset.read(1,window=window(dataset,(x,y-16000.,x+16000.,y)))
        land,district=outline.window(from_origin(x,y,50.,50.),data.shape)
        unbound.append(dict(tile=row['tile'],plate=plate,classification=row['reason'],
            missing_native_detailed_samples=int((land & district & (data==NO)).sum())))
    return dict(pending_mixed_classification_counts=dict(counts),missing_native_detailed_cells=sum(
        row['missing_native_detailed_samples'] for row in unresolved),mixed_with_measured_coverage_gaps=unresolved,
        auxiliary_deferred_without_source_branch=unbound)


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    registry=declared.record()['registry_sha256']
    pin=load_json(HERE/'PINNED.json')
    current=load_json(HERE.parent/'fa34'/pin['check']/'out/CHECK.json')
    owner=load_json(HERE.parent/'fa34'/(pin['check']+'_owner.result.json'))
    assert owner['exit_code']==owner['accounting']['active_processes']==0
    assert current['status']=='PASS' and current['all_tiles_verified'] and current['reference_verified']
    assert current['plots']==pin['squares'] and current['release']==pin['release'] and current['registry']==registry
    for path in (current['vrt'],current['queue'],current['ordinary_screen']):
        signed(path,current['release'])
    queue=load_json(STORE/current['queue'])
    waiting={tuple(row['tile']):row['branch'] for row in queue['remaining']}
    auxiliary=[]
    deferred=[]
    for row in queue['deferred']:
        name=row.get('branch',waiting.get(tuple(row['tile'])))
        if name is None:
            auxiliary.append(row)
        else:
            deferred.append(dict(row,branch=name))
    queue['deferred']=deferred
    regional=load_json(HERE.parent/'fm42/assemble_r2/out/ASSEMBLY.json')
    previous=load_json(HERE.parent/'fm43/assemble_r1/out/ASSEMBLY.json')
    earlier=load_json(HERE.parent/'fm41/assemble_r2/out/ASSEMBLY.json')
    first=load_json(HERE.parent/'fm39/assemble_r1/out/ASSEMBLY.json')
    baseline=load_json(STORE/regional['queue'])
    assert regional['squares']==previous['squares']==783 and previous['previous_assembly']==regional['release']
    base_identity=signed(previous['polar_vrt'],previous['release'])
    signed(regional['queue'],regional['regional_release'])
    exact_bounds={'o893':first['coast_bounds'],'o2450':regional['o2450_bounds'],'o57':previous['o57_bounds'],
        **{name:item['bounds'] for name,item in earlier['branches'].items()}}
    coast=load_json(HERE.parent/'fd43/verify_r1/out/VERIFIED.json')
    packets=sources(coast,root,registry)
    old_id={tuple(item['tile']):item['identity'] for item in baseline['completed']}
    additions=[item for item in queue['completed'] if item['identity']!=old_id.get(tuple(item['tile']))]
    names,overlap=installation_checks(queue,packets,exact_bounds)
    if overlap:
        save(args.out/'OVERLAP.json',dict(status='HOLD',queue=current['queue'],overlaps=overlap))
        return
    obsolete_proxy=(Path(regional['polar_vrt']).parent/'regional-mask.vrt').as_posix()
    signed(obsolete_proxy,regional['release'])
    seed=base_identity['sha256']+file_identity(STORE/current['vrt'])['sha256']+''.join(
        file_identity(STORE/info['files']['800']['terrain'])['sha256'] for info,_,_ in packets.values())
    tag=f"northern-{current['plots']}-eleven-branches-"+hashlib.sha256(seed.encode()).hexdigest()[:12]
    directory=f'terrain/fjords/v6/{tag}'
    shelves=load_json(HERE.parent/'fb37/mosaic_r2/out/MOSAIC.json')['shelf_sources']
    for shelf in shelves['shelves']:
        signed(shelf,shelves['release'])
    with tempfile.TemporaryDirectory(dir=args.work) as tmp,rasterio.open(STORE/previous['polar_vrt']) as parent:
        work=Path(tmp)
        regional_stage=work/'regional-mask.vrt'
        region=ET.parse(STORE/obsolete_proxy)
        nodes=region.findall('.//SourceFilename')
        assert len(nodes)==3
        old_registry=load_json(STORE/regional['regional_release'])
        for n in nodes:
            assert Path(n.text).relative_to(STORE).as_posix() in old_registry['files']
            n.text=str(STORE/current['vrt'])
        region.write(regional_stage,encoding='utf-8',xml_declaration=True)
        xml=ET.parse(STORE/previous['polar_vrt'])
        regional_nodes=[n for n in xml.findall('.//SourceFilename') if Path(n.text)==STORE/obsolete_proxy]
        assert len(regional_nodes)==2
        for n in regional_nodes:
            n.text=str(regional_stage)
        regional_backdrop=work/'backdrop.vrt'
        xml.write(regional_backdrop,encoding='utf-8',xml_declaration=True)
        branches={}
        for name,(record,proof,content) in packets.items():
            mask=work/(name+'-mask.vrt')
            terrain=record['files']['800']['terrain']
            with rasterio.open(STORE/terrain) as tile:
                paired_proxy(mask,STORE/terrain,tile)
                links=[]
                for i,band in enumerate(xml.findall('VRTRasterBand'),1):
                    index=len(band.findall('ComplexSource'))
                    place(band,mask,tile,i,parent.transform,('UseMaskBand','true'))
                    links.append(band.findall('ComplexSource')[index].find('SourceFilename'))
            branches[name]=dict(mask=mask,links=links,terrain=terrain)
        vfile=work/'LP-northern-fjords-50m.vrt'
        xml.write(vfile,encoding='utf-8',xml_declaration=True)
        charts,payload={},{}
        with rasterio.open(vfile) as merged,rasterio.open(regional_backdrop) as before:
            assert merged.transform==parent.transform and merged.shape==parent.shape
            for name,bound in exact_bounds.items():
                pos=window(merged,bound)
                np.testing.assert_array_equal(merged.read(window=pos),parent.read(window=pos))
            for name,(record,proof,data) in packets.items():
                field=branches[name]
                mask=data[0]!=NO
                pos=window(merged,names[name])
                actual=merged.read(window=pos)
                earlier_pair=before.read(window=pos)
                np.testing.assert_array_equal(actual[:,mask],data[:,mask])
                np.testing.assert_array_equal(actual[:,~mask],earlier_pair[:,~mask])
                with np.load(STORE/record['files']['800']['ownership']) as inputs:
                    fixed=inputs['fixed']
                    np.testing.assert_array_equal(actual[:,fixed],earlier_pair[:,fixed])
                rgb=work/f'{name}-shade.tif'
                with rasterio.open(STORE/field['terrain']) as tile:
                    context=relief(rgb,merged,tile)
                yy,xx=np.asarray(record['cells_missing_in_expanded_predecessor']).T
                wet_cells=np.column_stack((yy,xx))[actual[1,yy,xx]==0.]
                wet_cells=wet_cells[np.linspace(0,len(wet_cells)-1,3,dtype=int)]
                dry_cells=np.argwhere(mask & (actual[0]>75.) & (actual[1]==NO))
                dry_cells=dry_cells[np.linspace(len(dry_cells)//3,len(dry_cells)*2//3,2,dtype=int)]
                shade=f'{directory}/LP-F{PLATES[name]}-{name}-shaded-relief.tif'
                mask_path=f'{directory}/{name}-mask.vrt'
                charts[name]=dict(plate=PLATES[name],bounds=names[name],source=field['terrain'],
                    release=proof['release'],relief=shade,mask=mask_path,overlaid=int(mask.sum()),
                    passed_through=int((~mask).sum()),preserved_fixed=int(fixed.sum()),gaps=len(yy),
                    arcgis_probes=np.vstack((wet_cells,dry_cells)).tolist(),rendered=context,
                    varying_pair_cells=proof['differing_cell_values'])
                payload[shade]=(rgb,file_identity(rgb))
                payload[mask_path]=(field['mask'],file_identity(field['mask']))
        frame=NativeTransform.from_json(root/FRAME)
        verified=readback(vfile,current,Path(first['exact_F3']),first['valley_795'],first['trunk_763'],shelves['shelves'],frame,additions)
        native_probe={}
        for p in (1,2,3,4,5):
            available=[item for item in additions if item['plate']==p]
            if not available:
                continue
            item=available[0]
            with rasterio.open(STORE/item['terrain']) as src:
                pixels=np.argwhere(src.read(1)!=NO)
                native_probe[str(p)]=dict(terrain=item['terrain'],rc=pixels[len(pixels)//2].tolist())
        resolved={'LP_branch_'+name for name in names}
        with rasterio.open(vfile) as merged:
            residual=residual_coverage(merged,root,frame,queue,load_json(STORE/current['ordinary_screen']),resolved,auxiliary)
        remains=[row for row in queue['deferred'] if row['branch'] not in resolved]
        reasons=Counter(row['reason'] for row in remains)
        detail=[row for row in remains if 'unjoined water or missing ground' in row['reason']]
        specific=[row for row in remains if 'No substantive new dry fjord wall' not in row['reason']]
        rpath=f'{directory}/regional-mask.vrt'
        for node in regional_nodes:
            node.text=str(STORE/rpath)
        for name,branch in branches.items():
            for link in branch['links']:
                link.text=str(STORE/charts[name]['mask'])
        xml.write(vfile,encoding='utf-8',xml_declaration=True)
        prm=work/'projection.prj'
        prm.write_text(xml.find('SRS').text,encoding='utf-8')
        vv=f'{directory}/LP-northern-fjords-50m.vrt'
        index=f'restart/fjords/v6/{tag}/installation.json'
        record=dict(status='PASS',registry=registry,squares=current['plots'],snapshot=pin,
            previous_assembly=previous['release'],polar_vrt=vv,installation=index,
            exact_controls=verified,previous_local_extents=exact_bounds,local_branches=charts,
            checked_input_TIFFs=len(charts)*2,ordinary_arcgis_probes=native_probe,
            projection_display_name=previous['projection_display_name'],
            remaining=dict(ordinary=current['remaining_ordinary_screen'],
                mixed_or_numerically_deferred_before_local_overlays=current['remaining_mixed_or_numerically_deferred'],
                prior_queue_rows_resolved_by_local_overlays=sum(r['branch'] in resolved for r in queue['deferred']),
                deferred_reasons=dict(reasons),unresolved_explicit_detailed_deferrals=detail,named_other_deferrals=specific,
                measured_remaining_mixed_coverage=residual))
        journal=work/'installation.json'
        save(journal,record)
        for name,path in ((vv,vfile),(rpath,regional_stage),(index,journal),(f'{directory}/Cearoi-LP-northern-Lambert.prj',prm)):
            payload[name]=(path,file_identity(path))
        release=publish(STORE,tag,payload,dict(registry=registry,installation=index,regional=current['release'],
            previous=previous['release']),load_json(POLICY),work)
        for name,(_,identity) in payload.items():
            assert file_identity(STORE/name)==identity
        with rasterio.open(STORE/vv) as result:
            for name,(_,_,data) in packets.items():
                known=data[0]!=NO
                np.testing.assert_array_equal(result.read(window=window(result,names[name]))[:,known],data[:,known])
        save(args.out/'ASSEMBLY.json',dict(**record,release=release['manifest']))


if __name__=='__main__':
    dispatch(main)
