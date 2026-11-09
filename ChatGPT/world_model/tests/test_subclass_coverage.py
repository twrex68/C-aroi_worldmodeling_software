"""Coverage-pass logic tests; no local GIS assets and no terrain execution."""
import json
from pathlib import Path
import unittest

from world_model.contracts import ContractError
from world_model.subclass_coverage import (BLOCKED_ABSENT, BLOCKED_SCOPE, BOUND_PARTIAL,
                                           bbox_blocks_to_px, boxes_intersect, build_matrix,
                                           classify_row, feature_bbox)

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "ChatGPT/world_model/profiles/lp_production_manifest_v1.json"


def synthetic_inventory(manifest: dict) -> dict:
    """A minimal legacy inventory consistent with the committed manifest."""
    instances = []
    for index, row in enumerate(manifest["districts"]):
        instances.append({
            "district_instance_id": row["id"],
            "note": "synthetic",
            "glacial": False,
            "boundary_contract": {"contract_ids": []},
            "geometry": {"bbox_blocks": [0, index % 80, 1, index % 80 + 1],
                         "area_km2": 100.0, "mean_lat": 50.0},
        })
    return {"block_px": 96, "coverage": {"native_shape": [7572, 8192]},
            "instances": instances}


class SubclassCoverageTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_binding_states_are_explicit_and_scope_is_enforced(self):
        scope = {"bank": {"LP-E024"}}
        bound = classify_row({"id": "LP-E024", "class_id": "D09", "bank_ids": ["bank"]}, scope, {"D09"})
        self.assertEqual(bound["binding"], BOUND_PARTIAL)
        same_class = classify_row({"id": "LP-E019", "class_id": "D09", "bank_ids": []}, scope, {"D09"})
        self.assertEqual(same_class["binding"], BLOCKED_SCOPE)
        other = classify_row({"id": "LP-E041", "class_id": "D15", "bank_ids": []}, scope, {"D09"})
        self.assertEqual(other["binding"], BLOCKED_ABSENT)
        with self.assertRaisesRegex(ContractError, "outside its declared scope"):
            classify_row({"id": "LP-E019", "class_id": "D09", "bank_ids": ["bank"]}, scope, {"D09"})

    def test_block_rectangles_and_intersection_boundaries(self):
        self.assertEqual(bbox_blocks_to_px([0, 0, 0, 0], 96, (7572, 8192)), (0, 0, 96, 96))
        self.assertEqual(bbox_blocks_to_px([78, 85, 78, 85], 96, (7572, 8192))[2:], (7572, 8192))
        with self.assertRaises(ContractError):
            bbox_blocks_to_px([2, 0, 1, 0], 96, (7572, 8192))
        self.assertTrue(boxes_intersect((0, 0, 10, 10), (9, 9, 20, 20)))
        self.assertFalse(boxes_intersect((0, 0, 10, 10), (10, 0, 20, 10)))  # touching edge

    def test_feature_bbox_collects_nested_points_and_ignores_booleans(self):
        feature = {"kind": "trunk", "nested": [{"y": 5.0, "x": 7.0}],
                   "deep": {"more": [{"y": 1.0, "x": 2.0, "flag": True}]},
                   "bools": {"y": True, "x": False}}
        self.assertEqual(feature_bbox(feature), (1.0, 2.0, 5.0, 7.0))
        self.assertIsNone(feature_bbox({"kind": "empty"}))

    def test_matrix_blocks_everything_except_the_declared_binding(self):
        inventory = synthetic_inventory(self.manifest)
        composition = {"window": {"y0": 0, "x0": 0, "h": 10, "w": 10},
                       "features": [
                           {"tier": "authored_stroke", "kind": "trunk_valley",
                            "centreline_native": [{"y": 10.0, "x": 10.0}, {"y": 50.0, "x": 50.0}]},
                           {"tier": "generated", "kind": "secondary",
                            "centreline_native": [{"y": 7000.0, "x": 10.0}]},
                           {"tier": "authored_stroke", "kind": "note_only"},
                       ]}
        matrix = build_matrix(self.manifest, inventory, composition, None)
        self.assertEqual(matrix["district_count"], 105)
        self.assertEqual(matrix["bound_partial"], ["LP-E024"])
        self.assertEqual(matrix["blocked_count"], 104)
        self.assertFalse(matrix["production_ready"])
        self.assertFalse(matrix["production_authorized"])
        states = {state for entry in matrix["classes"].values() for state in entry["binding_states"]}
        self.assertEqual(states, {BOUND_PARTIAL, BLOCKED_SCOPE, BLOCKED_ABSENT})
        first = matrix["rows"][0]
        self.assertEqual(first["authored_composition"]["authored_strokes"], 1)
        self.assertEqual(matrix["unassigned_composition_features"], 2)

    def test_matrix_refuses_a_disagreeing_inventory(self):
        inventory = synthetic_inventory(self.manifest)
        inventory["instances"][0]["district_instance_id"] = "LP-E999"
        with self.assertRaisesRegex(ContractError, "disagree"):
            build_matrix(self.manifest, inventory, None, None)
