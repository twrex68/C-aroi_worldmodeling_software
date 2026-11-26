"""Join a shelf half-grid and a basin half-grid on the archived Minith transverse section."""
from pathlib import Path
import sys
import numpy as np
import cearoi_metric_v1 as metric
import cearoi_passages_v1 as passages
import cearoi_s12_sheet_geom_v3 as geom
import cearoi_world_stitch_lib_v1 as tiles

D = Path(__file__).resolve().parent
E = D.parent
ROOT = D.parents[3]
sys.path.insert(0, str(E/'nj21'))
from join import inventoried, output, read, save
from world_model.marine_connectivity import ordered_water_path


class PassageChart:
    """Local tangent plane on Cëaroi with the origin on the archived thalweg."""
    def __init__(self):
        source = inventoried(E/'mp22', 'check_r4/out/BED.json')
        p = Path(source['archive'])
        assert tiles.sha256(p) == source['sha256']
        with np.load(p) as pack:
            self.bed, self.wet = pack['z_bed'], pack['wet']
            line = pack['thalweg_yx'][:, ::-1] + [1050,1850]
        self.center = np.array(source['sill_xy'])
        lat = metric.WORLD_LAT_MAX * (1 - 2*(self.center[1]+.5)/3848)
        self.scale = metric.KM_PER_DEG * 1000 * np.array([
            360/8192*np.cos(np.radians(lat)), 2*metric.WORLD_LAT_MAX/3848])
        index, = np.flatnonzero((line == self.center).all(axis=1))
        along = (line[index+6] - line[index-6]) * self.scale
        along = along / np.linalg.norm(along)
        if along[0] < 0:
            along = -along
        self.axes = np.array([along, [-along[1],along[0]]])
        manifest = ROOT/'v3_new_world/modeling/intermediates/rf1/world_master_20261001_b1_v1/stitch_input_manifest.json'
        assert tiles.sha256(manifest)=='fe7c7220f26f204af0c15d43f616a700fe92c14777ff89189d348e01a3b8866d'
        sources = read(manifest)['sources']
        self.sheets = []
        for slug in ('lp','arisca_ulthwain','farhold_group'):
            row = next(r for r in sources if r['slug']==slug)
            for key in ('partition','transform'):
                assert tiles.sha256(Path(row[key]['path']))==row[key]['sha256']
            with np.load(row['partition']['path']) as pack:
                self.sheets.append((geom.sheet_geom(slug),pack['cls']))

    def sample(self, along, across):
        along, across = np.broadcast_arrays(along,across)
        points = np.stack([along,across],axis=-1) @ self.axes / self.scale + self.center
        x,y = points[...,0],points[...,1]
        lon = (x+.5)*360/8192
        lat = metric.WORLD_LAT_MAX*(1-2*(y+.5)/3848)
        iy,ix = np.floor(y+.5).astype(int)-1850,np.floor(x+.5).astype(int)-1050
        assert iy.min()>=0 and ix.min()>=0 and iy.max()<self.bed.shape[0] and ix.max()<self.bed.shape[1]
        cover = np.zeros(x.shape,np.uint8)
        foreign = np.zeros(x.shape,bool)
        for i,(frame,classes) in enumerate(self.sheets):
            cy,cx = frame.inverse(lat,lon)
            yy,xx = np.floor(cy+.5).astype(int),np.floor(cx+.5).astype(int)
            hit = (yy>=0)&(xx>=0)&(yy<classes.shape[0])&(xx<classes.shape[1])
            cover[hit] |= 1<<i
            foreign[hit] |= classes[yy[hit],xx[hit]]!=0
        supported = self.wet[iy,ix] & (cover>0) & ~foreign
        return np.where(supported,self.bed[iy,ix],np.nan), cover, supported


def run(out, chart=None):
    if chart is None:
        chart = PassageChart()
    routes = inventoried(E/'mp22','check_r5/out/PASSAGE.json')['results']
    fixture = inventoried(E/'mp22','fixture_r1/out/FIXTURES.json')['contract']
    threshold = fixture['passable_depth_threshold_m']
    contract = dict(id='PASS-MINITH',passable_width_km=fixture['passable_width_km'],
                    sill_depth_m=-fixture['throat_floor_m'])
    results = {}
    for extent in (100,120):
        radius = extent*500
        fields, ports = {}, {}
        for sea,half,pitch in [('Libera','shelf',250),('Kunis','basin',1000)]:
            along = np.arange(-radius,1,pitch) if half=='shelf' else np.arange(0,radius+1,pitch)
            across = np.arange(-radius,radius+1,pitch)
            z,cover,wet = chart.sample(along[None,:],across[:,None])
            fields[half+'_bed_m'] = z
            fields[half+'_coverage'] = cover
            fields[half+'_wet'] = wet
            # Start at the first archived approach vertex inside this half-grid.
            path = np.array(routes[sea]['path_world_xy'])
            local = ((path-chart.center)*chart.scale) @ chart.axes.T
            inside = ((local[:,0]>=along[0])&(local[:,0]<=along[-1])&
                      (abs(local[:,1])<=radius))
            k = int(np.flatnonzero(inside)[0])
            goal = (len(across)//2,int(np.flatnonzero(along==0)[0]))
            start = tuple(np.rint((local[k,::-1]-[across[0],along[0]])/pitch).astype(int))
            walk = ordered_water_path((z<=-threshold).astype(np.uint8),start,goal)
            ports[sea] = dict(source_xy=path[k].tolist(),source_index=k,grid_rc=list(map(int,start)),
                steps=len(walk)-1 if walk else None)
            fields[half+'_route_rc'] = np.array(walk or [],np.int32).reshape(-1,2)
        # Each 1 km face carries the sum of four 250 m faces. The bed stays at
        # its archived elevation. Only the solver's exchange areas are scaled.
        offsets = np.arange(-radius+125,radius,250)
        face_z,_,_ = chart.sample(0,offsets)
        deep = face_z<=-threshold
        middle = len(deep)//2
        assert deep[middle-1:middle+1].all()
        lo,hi=middle-1,middle
        while lo>0 and deep[lo-1]:
            lo-=1
        while hi+1<len(deep) and deep[hi+1]:
            hi+=1
        assert lo>0 and hi+1<len(deep), 'section is clipped at chart boundary'
        valid = np.zeros_like(deep)
        valid[lo:hi+1]=True
        depths = np.where(valid,-face_z,0).astype(np.float64)[:,None]
        raw = float(depths.sum()*250)
        cells = [(int(r),0) for r in np.flatnonzero(valid)]
        corrected,scale = passages.apply_to_depth(contract,dict(cells=cells,raster_area_m2=raw,
            contract_area_m2=passages.contract_area_m2(contract)),depths)
        areas = corrected[:,0]*250
        fields.update(face_bed_m=face_z,face_open=valid,shelf_face_area_m2=areas,
                      basin_face_area_m2=areas.reshape(-1,4).sum(axis=1))
        name = f'minith_{extent}.npz'
        np.savez_compressed(out/name,**fields)
        results[extent] = dict(file=name,sha256=tiles.sha256(out/name),ports=ports,
            raw_width_km=float(valid.sum()*.25),raw_area_m2=raw,solver_area_m2=float(areas.sum()),scale=scale)
    save(out/'JOINS.json',dict(fixtures=results,source_sill_xy=chart.center.tolist(),axes=chart.axes.tolist(),
        metres_per_world_pixel_xy=chart.scale.tolist(),threshold_m=threshold,contract=contract,
        depth_support='Nearest archived modeled bed, native ocean required on every overlapping sheet.'))


if __name__=='__main__':
    run(output())
