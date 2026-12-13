"""Expose immediate numeric lake dependencies without importing producers."""
import importlib.util
from pathlib import Path

from world_model.evidence.wa33.common import dispatch


def main(a):
    helper = Path(__file__).with_name('CEAROI_PHYS_LOG_feature-source-reader_v1.py')
    spec = importlib.util.spec_from_file_location('audit_lake_source_extractor', helper)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    names = (
        'carrand_water_terrain_reader', 'saral_bank_preview',
        'saral_width_revision_reader', 'saral_wet_network',
        'saral_bank_join_reader', 'saral_mapped_relief',
        'carrand_lake_reconstruction', 'carrand_estuary_bed_reader',
        'carrand_falls_edge_reader', 'inventory_carrand',
        'carrand_fjord_source', 'build_carrand_families',
        'build_carrand_initial_stamps', 'build_carrand_fabric',
    )
    reader.GROUPS = {
        name: 'ChatGPT/model_update_review_20261009/tools/' + name + '_v*.py'
        for name in names
    }
    reader.main(a)


if __name__ == '__main__':
    dispatch(main)
