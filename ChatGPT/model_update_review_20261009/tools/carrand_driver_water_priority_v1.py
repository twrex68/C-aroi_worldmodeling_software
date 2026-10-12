"""Current physical water and dry islands supersede inherited semantic flags."""
import numpy as np


def apply(cls,protect,outlets,current_water,dry_island):
    shape=cls.shape
    if any(a.shape!=shape for a in (protect,outlets,current_water,dry_island)):
        raise ValueError('Water-priority fields must have identical registration')
    wet=np.asarray(current_water,bool);isl=np.asarray(dry_island,bool)
    if np.any(wet&isl):raise ValueError('Water and dry-island controls overlap')
    water=(np.isin(cls,(0,1,2))|wet)&~isl
    fixed=np.asarray(protect,bool)|wet|isl
    effective_outlets=(np.asarray(outlets,bool)|wet)&~isl
    return dict(water=water,protect=fixed,outlets=effective_outlets)
