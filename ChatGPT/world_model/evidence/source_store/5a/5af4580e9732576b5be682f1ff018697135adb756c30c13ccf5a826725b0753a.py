from pathlib import Path
import design_carrand_named_lake_bed_v2 as design
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import PKG
design.PROFILE=PKG/'profiles/carrand_named_lake_bed_carrand_v1.json'
if __name__=='__main__':raise SystemExit(bounded.run(__file__,design.PROFILE,design.worker,extra_sources=(Path(design.__file__),Path(design.inv.__file__),Path(design.survey.__file__))))
