"""Bounded fresh Carrand regional source membership."""
from pathlib import Path
import carrand_regions_v1 as regions
import carrand_source_noise_v1 as noise
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import PKG
PROFILE=PKG/'profiles/carrand_region_lp1_v1.json'
if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,lambda report:regions.worker(report,PROFILE),
        extra_sources=(Path(regions.__file__),Path(noise.__file__),Path(reader.__file__),Path(inventory.__file__),Path(seeds.__file__))))
