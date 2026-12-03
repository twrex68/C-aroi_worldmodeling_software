"""Load the two-hook local copy with the installed native runout unchanged."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def component():
    # Package qualification preserves the published component's relative imports.
    spec = spec_from_file_location('landlab.components.bedrock_landslider.cearoi_recorded',
                                  Path(__file__).with_name('bedrock_landslider.py'))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.BedrockLandslider
