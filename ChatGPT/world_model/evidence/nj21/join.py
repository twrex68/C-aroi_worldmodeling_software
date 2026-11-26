"""Bounded Corprey outlet replay on the existing shore charts and a C2 control window."""
import argparse
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import cearoi_metric_v1 as planet
import cearoi_sheet_geom_v2 as sheets
import cearoi_world_stitch_lib_v1 as tiles

D = Path(__file__).resolve().parent
ROOT = D.parents[3]
SH = D.parent / 'sh21'
BH = D.parent / 'bh21'


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def save(p, data):
    p.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', encoding='utf8')


def output():
    parser = argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key, type=Path, required=True)
    p = parser.parse_args().out
    p.mkdir(parents=True, exist_ok=True)
    def failure(kind,value,tb):
        (p/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,tb)),encoding='utf8')
    sys.excepthook = failure
    return p


def inventoried(round_dir, rel):
    p = round_dir / rel
    key = p.relative_to(ROOT).as_posix()
    row = next(r for r in read(round_dir/'checkpoint/RETENTION.json')['files'] if r['path']==key)
    assert tiles.sha256(p) == row['sha256'], key
    return read(p)


def add_section(fields, meta, port, pitch, grade, reach, stage):
    """Give each wet cell on the section its covered interval and two physical bed faces."""
    wet = fields['native_class'] == 0
    row,col = port
    assert not wet[row-1,col] and wet[row,col]
    fields['marine_stage_m'] = np.where(wet,stage,np.nan)
    for key in ('support_m','bed_in_m','bed_out_m'):
        fields[key] = np.full(wet.shape,np.nan)
    for i in range(int(np.ceil(reach/pitch))):
        station = row+i,col
        if not wet[station]:
            break
        start,end = i*pitch,min((i+1)*pitch,reach)
        fields['support_m'][station] = end-start
        fields['bed_in_m'][station] = stage-grade*start
        fields['bed_out_m'][station] = stage-grade*end
    meta.update(port_rc=list(port),pitch_m=pitch,stage_m=stage,support_limit_m=reach,
                section_note='One fixture column, cell-face elevations. Third native cell has partial coverage.')


def parent_window(n, pitch, path, z, cls, lake, geo):
    # Centre the first wet row at half a pitch past the last C2 dry/wet interface.
    # The original link is diagonal. The midpoint is a source-cell corner.
    delta = path[-1]-path[-2]
    origin = (path[-1]+path[-2])*.5
    lat,lon = geo.latlon(*origin)
    ns,ew = geo.nt.world_px_km(lat)
    metre_jac = np.diag([ns*1000,ew*1000]) @ geo.nt.jacobian()
    along = metre_jac @ delta
    along = along / np.linalg.norm(along)
    right = np.array([-along[1],along[0]])
    axes = np.linalg.solve(metre_jac, np.column_stack((along,right)))
    rows,cols = np.indices((n,n))
    offsets = np.stack(((rows+.5-n//2)*pitch,(cols-n//2)*pitch),axis=0)
    y,x = origin[:,None,None]+np.einsum('ij,jkl->ikl',axes,offsets)
    iy,ix = np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)
    fields = dict(native_class=cls[iy,ix],lake_id=lake[iy,ix],parent_height_m=z[iy,ix],
                  source_y=iy.astype('int32'),source_x=ix.astype('int32'),
                  route_yx=path,route_height_m=z[tuple(path.T)])
    meta = dict(analytical=True,geometry='nearest native LP controls on a local tangent chart',
                origin_yx=origin.tolist(),origin_latlon=[float(lat),float(lon)],
                along_south_east=along.tolist(),right_south_east=right.tolist())
    return fields,meta


def main(out):
    profile = inventoried(BH,'measure_r2/out/PROFILE.json')
    shore = next(p for p in profile if p['m']==0)
    end = next(p for p in profile if p['m']==116)
    assert profile[-1]['m']==117 and profile[-1]['z_m'] is None
    grade = (shore['z_m']-end['z_m']) / end['m']
    witness = inventoried(SH,'check_r3/out/ROUTES.json')['results']['Kunis']['witness']
    path = np.array(witness['native_path_yx'],dtype='int32')
    src = read(D.parent/'fq21/native_r2/out/BINDING.json')['sources']
    for key in ('partition','parent'):
        assert tiles.sha256(ROOT/src[key]['path']) == src[key]['sha256']
    z = np.load(ROOT/src['parent']['path'],mmap_mode='r')
    with np.load(ROOT/src['partition']['path']) as data:
        cls,lake = data['cls'],data['lake_id']
    stage = float(z[tuple(path[-1])])
    assert stage == 0 and cls[tuple(path[-1])] == 0 and lake[tuple(path[-1])] == 0
    geo = sheets.sheet_geom('lp')
    original = SH/'fixture_r1/out'
    records = []
    for rec in inventoried(SH,'fixture_r1/out/TILES.json'):
        p = original/rec['file']
        assert tiles.sha256(p) == rec['file_sha256']
        fields,meta = tiles.read_tile(p)
        n = fields['native_class'].shape[0]
        pitch = float(meta['dlat_deg'] * planet.KM_PER_DEG * 1000)
        island = np.argwhere(fields['land_id']==31)
        assert island.shape == (1,2)
        row,col = map(int,island[0])
        add_section(fields,meta,(row+1,col),pitch,grade,end['m'],stage)
        records.append(tiles.write_tile(out,rec['tile_id'],fields,meta,sorted(fields)))
        if not meta['strait_blocked']:
            fields,meta = parent_window(n,pitch,path,z,cls,lake,geo)
            add_section(fields,meta,(n//2,n//2),pitch,grade,end['m'],stage)
            records.append(tiles.write_tile(out,f'{n}_corprey',fields,meta,sorted(fields)))
    save(out/'JOINS.json',dict(grade=grade,grade_inputs_m=[0,end['m']],records=records,
         source_parent=src['parent']['sha256'],source_partition=src['partition']['sha256']))


if __name__ == '__main__':
    main(output())
