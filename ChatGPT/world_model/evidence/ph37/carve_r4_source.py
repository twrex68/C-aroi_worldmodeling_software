"""Run the existing terrain constructor with its tested exact valley evaluation shortcut."""

from pathlib import Path

from world_model.evidence.ph37 import carve
from world_model.evidence.ph37.exact_hills import exact_hill_evaluation
from world_model.evidence.wa33.common import dispatch, write
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent


def main(args):
    proof=HERE/'timing_r2/out/EFFICIENCY.json'
    exact=HERE.parent/'lh37/pruning_r1/out/BOUNDS.json'
    assert load_json(proof)['status']=='PASS'
    assert load_json(exact)['status']=='PASS'
    with exact_hill_evaluation():
        carve.main(args)
    report=args.out/'CARVED.json'
    record=load_json(report)
    write(report,record|dict(efficiency_fixtures=file_identity(proof),efficient_evaluator=file_identity(HERE/'efficient_field.py'),
          conservative_pruning=file_identity(HERE.parent/'lh37/curve_bounds.py'),actual_positive_parity=file_identity(exact),
          evaluator_context=file_identity(HERE/'exact_hills.py')))


if __name__=='__main__':
    dispatch(main)
