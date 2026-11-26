"""Write georeferenced, co-registered mouth and shelf profiles through the existing stitch tile writer."""
import numpy as np
from mouth import D,geom,output,read,save,sources,tiles


def run(out,fine=D/'build_r3/out',sea=D/'build_r2/out',body=1):
    walls=read(fine/'WALLS.json')
    shelf=read(sea/'SHELF.json')
    frame=geom.sheet_geom('lp')
    center=np.array(walls['chart_center_yx'])
    matrix=np.array(walls['native_to_along_across_m'])
    vertices=np.array(shelf['route_yx'])
    distances=np.array(shelf['distance_m'])
    with np.load(sources()['partition']) as p:
        cls=p['cls']
    rows=[]
    for size,file in walls['fixtures'].items():
        with np.load(fine/file) as z:
            fields={k:z[k] for k in z.files}
        for pitch in (50,250):
            with np.load(sea/f'profile_{pitch}.npz') as z:
                stations=z['distance_m']
                yx=np.column_stack([np.interp(stations,distances,a) for a in vertices.T])
                iy,ix=np.floor(yx+.5).astype(int).T
                assert np.all(cls[iy[1:],ix[1:]]==0)
                xy=(yx-center)@matrix
                fields[f'shelf_along_across_m_{pitch}']=xy
                fields[f'shelf_yx_{pitch}']=yx
                fields[f'shelf_station_m_{pitch}']=stations
                fields[f'shelf_diagnostic_m_{pitch}']=z['bed_m']
                fields[f'shelf_control_only_m_{pitch}']=z['control_only_bed_m']
                fields[f'shelf_control_{pitch}']=z['fixed_control']
        meta=dict(schema='r13-mouth-to-receiving-shelf-fixture-v1',source_body=f'LP-R13-FJ{body}-MOUTH',
            extent_km=int(size),axes='rows across, columns along, origin at central node',grid_pitch_m=[50,250],
            chart_center_yx=walls['chart_center_yx'],native_to_along_across_m=matrix.tolist(),
            chart_center_latlon=walls['chart_center_latlon'],native_sheet='lp',
            offshore_face_yx=shelf['face_yx'],offshore_endpoint_latlon=shelf['endpoint_latlon'],
            fixed_stage_m=0,datum='Cëaroi sea level',unsupported='NaN on control-only bed',
            scope='Bounded fixture. Only the two shelf endpoints constrain the diagnostic transect.')
        rows.append(tiles.write_tile(out,f'lp_r13_fj{body}_'+size,fields,meta,sorted(fields)))
    save(out/'TILES.json',dict(records=rows))


if __name__=='__main__':
    run(output())
