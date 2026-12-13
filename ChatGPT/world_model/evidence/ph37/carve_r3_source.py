"""Run the existing terrain constructor with its tested exact valley evaluation shortcut."""

from pathlib import Path

from world_model.evidence.lh37 import curve_bounds
from world_model.evidence.ph37 import carve, efficient_field
from world_model.evidence.wa33.common import dispatch, write
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent


def main(args):
    proof=HERE/'timing_r2/out/EFFICIENCY.json'
    exact=HERE.parent/'lh37/pruning_r1/out/BOUNDS.json'
    assert load_json(proof)['status']=='PASS'
    assert load_json(exact)['status']=='PASS'
    original=curve_bounds._evaluate
    curve_bounds._evaluate=efficient_field.contribution
    try:
        with curve_bounds.conservative_curve_bounds():
            carve.main(args)
    finally:
        curve_bounds._evaluate=original
    report=args.out/'CARVED.json'
    record=load_json(report)
    write(report,record|dict(efficiency_fixtures=file_identity(proof),efficient_evaluator=file_identity(HERE/'efficient_field.py'),
          conservative_pruning=file_identity(HERE.parent/'lh37/curve_bounds.py'),actual_positive_parity=file_identity(exact)))


if __name__=='__main__':
    dispatch(main)
