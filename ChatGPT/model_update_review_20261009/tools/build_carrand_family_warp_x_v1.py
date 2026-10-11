"""Bounded native family warp, x axis."""
from pathlib import Path
import carrand_family_warp_v1 as warp
import build_carrand_family_warp_v1 as build
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import PKG
PROFILE = PKG/'profiles/carrand_family_warp_x_v1.json'
if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, lambda report: build.worker(report, PROFILE),
        extra_sources=(Path(warp.__file__), Path(build.__file__))))
