"""Construct independently owned 50 m terrain on the registered LP coastal level plains."""
import hashlib
import io
import math
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
import l3_plains_stage_v153 as plains
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError
from .district_carver import (LEVEL_PLAIN_FORM, LEVEL_PLAIN_PROFILE, LEVEL_PLAIN_PROFILE_SHA256,
                              NETWORK_FORM_CODE_PATHS)
from .lp_district_window import INPUTS, grid_window
from .lp_level_plain_bindings import AcceptedPlains, MANIFEST, MASKS
from .lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from .lp_terrain_bindings import MODEL, checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json

CENSUS = MODEL / 'evidence/co28/plan_r1/out'
TILES_SHA = 'c026983756b5932b7b5f69d9124385b4f8151075df1763418e2482de743c677e'
FACES_SHA = '0e0501130acb0f9bd6cbe6a8ba3872c592252fa541dbb25b77200e3982e9f9b0'
GRADE = 0.060
SEED = 20261119

def require(ok, message):
    if not ok:
        raise ContractError(message)


class ReviewedCoasts:
    """A batch holds verified immutable controls and accepts only an inventoried tile ID."""

    def __init__(self, root):
        self.root = Path(root)
        self.partition = self.root / INPUTS['partition'][0]
        checked_sha(self.partition, INPUTS['partition'][1])
        location = self.root / TRANSFORM
        checked_sha(location, TRANSFORM_SHA)
        self.transform = NativeTransform.from_json(location)
        self.accepted = AcceptedPlains()
        checked_sha(CENSUS / 'TILES.json', TILES_SHA)
        checked_sha(CENSUS / 'COAST.json', FACES_SHA)
        plan = load_json(CENSUS / 'TILES.json')
        controls = load_json(CENSUS / 'COAST.json')
        require(plan['controls_sha256'] == FACES_SHA and controls['accepted_mask_sha256'] == MASKS[1]
                and controls['partition_sha256'] == INPUTS['partition'][1] and controls['marine_anchor'] == [2336,7136],
                'Marine shore identities disagree')
        self.faces = {tuple(record) for record in controls['faces']}
        self.tiles = {r['id']:r for r in plan['tiles']}
        scalar = MODEL.parents[1] / LEVEL_PLAIN_PROFILE
        checked_sha(scalar, LEVEL_PLAIN_PROFILE_SHA256)
        self.targets = load_json(scalar)['typical_values']
        self.sources = dict(coastal_ownership=TILES_SHA, shore_contacts=FACES_SHA,
                            partition=INPUTS['partition'][1], transform=TRANSFORM_SHA, accepted=MANIFEST[1],
                            mask=MASKS[1], scalars=LEVEL_PLAIN_PROFILE_SHA256)
        self.code = {p:file_identity(MODEL.parents[1]/p)['sha256'] for p in NETWORK_FORM_CODE_PATHS}
        self.code['lp_reviewed_coast.py'] = file_identity(Path(__file__))['sha256']

    def geometry(self, tile):
        box = tile['native_bbox']
        declared.require_inside('lp', box, root=self.root)
        y0,x0 = tile['frontage_yx']
        h,w = tile['shape']
        first,last = tile['rows']
        base_lat,base_lon = self.transform.latlon(y0,x0+.5)
        dlat = .05 / planet.KM_PER_DEG
        lat = base_lat - np.arange(first,last+1)*dlat
        dlon = dlat / math.cos(math.radians(base_lat-tile['grid_south_row']*dlat))
        cols = np.arange(1-w,1)+.5
        lon = base_lon+cols*dlon
        frame = dict(H=h,W=w,lat_n=float(lat[0]+dlat/2),lon_w=float(lon[0]-dlon/2),dlat_deg=dlat,dlon_deg=dlon)
        origin = np.asarray(self.transform.latlon(y0,x0))
        matrix = np.column_stack([np.asarray(self.transform.latlon(y0+1,x0))-origin,
                                  np.asarray(self.transform.latlon(y0,x0+1))-origin])
        delta = np.broadcast_arrays(lat[:,None]-origin[0],lon[None,:]-origin[1])
        sample = np.linalg.solve(matrix,np.stack([v.ravel() for v in delta]))
        ny,nx = np.floor(sample+np.array([y0,x0])[:,None]+.5).astype(np.int16).reshape(2,h,w)
        actual_box = [int(ny.min()),int(nx.min()),int(ny.max())+1,int(nx.max())+1]
        require(actual_box == box, 'Physical frame exceeds its owned native footprint')
        accepted,placement = self.accepted.window(box)
        local = (ny-box[0],nx-box[1])
        dry = accepted['accepted_level_plain'][local]
        wet = grid_window(self.partition,'cls',box)[local] == 0
        require(np.all(dry[:,:-1]) and np.all(wet[:,-1]) and np.all(dry^wet),
                'Native classes or accepted assignment differ from signed coast')
        shore = set(zip(ny[:,-2],nx[:,-2],ny[:,-1],nx[:,-1]))
        require(shore <= self.faces, 'Coastal sea receiver lacks a verified path to fixed marine water')
        return frame,lat,lon,cols,ny,nx,dry,wet,placement

    def execute(self, tile_id, out, *, resume=False):
        tile = self.tiles[tile_id]
        out = Path(out)
        declared.require_inside('lp', tile['native_bbox'], root=self.root)
        # The producer works in a local chart. Give different native frontages
        # distinct, stable realizations without selecting seeds by their results.
        front_y,front_x = tile['frontage_yx']
        seed = SEED + front_y*8192 + front_x
        profile = dict(id=tile_id,seed=seed,regional_fall_m_per_km=GRADE)
        provenance = dict(profile=profile,sources=self.sources,code=self.code)
        signature = hashlib.sha256(canonical_bytes(provenance)).hexdigest()
        h,w = tile['shape']
        out.mkdir(parents=True,exist_ok=True)
        with _writer_lock(out/'coast.lock'):
            store = CheckpointStore(out/'journal',signature,max_blob_bytes=50*h*w+65536,max_entries=1)
            prior = store.recover()
            if prior:
                require(resume, 'Existing coast journal requires explicit resume')
                return prior[0]['state']
            frame,lat,lon,cols,ny,nx,dry,wet,placement = self.geometry(tile)
            dx = planet.KM_PER_DEG*1000*frame['dlon_deg']*np.cos(np.radians(lat))
            base = (np.maximum(-cols[None,:]*dx[:,None],0.)*(GRADE/1000)).astype(np.float32)
            boundary = np.zeros(dry.shape,bool)
            boundary[[0,-1],:] = True
            boundary[:,[0,-1]] = True
            settings = dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*self.targets['relief_1km_mw_m'])
            z,network,report = plains.carve_reference_district_network_first_form(
                base,np.zeros_like(dry),boundary,wet,self.targets,metric_frame=frame,spacing_m=50.,seed=seed,
                enabled=True,taper_m=1000.,construction=settings)
            require(report['component_drainage_pass'] and np.all(z[wet]==0) and np.all(z[dry]>0)
                    and np.any(z[dry]!=base[dry]), 'Wet datum, maximum support or terrain drainage failed')
            state = dict(schema='lp-reviewed-coastal-height-v1',request=profile,placement=placement,
                         frame=frame,native_bbox=tile['native_bbox'],block=tile['block'],district=tile['district'],
                         datum='planet mean sea level',pitch_y_m=50.,pitch_x_range_m=[float(dx.min()),float(dx.max())],
                         land_cells=int(dry.sum()),marine_stage_cells=int(wet.sum()),constructor=LEVEL_PLAIN_FORM,
                         source_sha256=self.sources,code_sha256=self.code,targets=self.targets,sea_stage_m=0.,
                         regional_grade_m_per_km=GRADE,conditioning_applied=report['conditioning_applied'],
                         maximum_terrain_lift_m=float((z-base).max()),minimum_land_m=float(z[dry].min()),
                         maximum_land_m=float(z[dry].max()),shoreline_basis='shared native land/sea face',
                         regional_boundary_basis='seaward grade at side and landward margins',
                         shape_acceptance='awaits independent raw readback',full_sheet_complete=False)
            with io.BytesIO() as stream:
                np.savez_compressed(stream,land_height_m=np.where(dry,z,np.nan),water_surface_m=np.where(wet,z,np.nan),
                                    receiver=network['receiver'],native_y=ny,native_x=nx,latitude=lat,longitude=lon)
                store.commit(stream.getvalue(),state)
            return state
