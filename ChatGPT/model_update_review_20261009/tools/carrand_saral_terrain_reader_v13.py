"""Compose the accepted estuary after all existing lake/river/island fields."""
import numpy as np
from carrand_saral_terrain_reader_v11 import SaralSystemTerrain as PriorTerrain
from carrand_estuary_bed_reader_v1 import EstuaryBed
import carrand_falls_edge_reader_v1 as edge_reader


class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest)
        inp=self.record['inputs']
        self.estuary=EstuaryBed(self.base,inp['estuary_transition_approval'],inp['estuary_native_support'])

    def sample_native(self,y,x):
        out=super().sample_native(y,x)
        new=self.estuary.sample_native(y,x)
        use=new['supported']&(out['kind']==0)
        # Existing accepted water, all fine island masks, and dry-bank source
        # controls retain precedence. Estuary support must never erase them.
        if np.any(use&((out['bank_contributors']>0)|out['valley_grade_applied'])):
            raise ValueError('Estuary would overlap an accepted land control')
        out['kind'][use]=1;out['feature_id'][use]=7
        out['solid_m'][use]=new['bed_m'][use]
        out['water_m'][use]=0.;out['depth_m'][use]=-new['bed_m'][use]
        out['estuary_applied']=use
        out['water_is_mean_sea_reference']=use.copy()
        edge=edge_reader.sample(self.base.falls,y,x,out['kind']==0)
        v=edge['applied']
        if np.any(v&((out['bank_contributors']>0)|out['valley_grade_applied'])):raise ValueError('Falls edge overlaps an accepted land control')
        out['kind'][v]=1;out['feature_id'][v]=5
        out['solid_m'][v]=edge['bed_m'][v];out['water_m'][v]=edge['water_m'][v]
        out['depth_m'][v]=edge['water_m'][v]-edge['bed_m'][v]
        out['falls_edge_extended']=v
        return out
