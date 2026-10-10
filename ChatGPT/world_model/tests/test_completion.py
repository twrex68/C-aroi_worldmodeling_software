from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from world_model.completion import StageContract, publish_completion, validate_completion
from world_model.contracts import ContractError
from world_model.safe_io import array_headers, file_identity, load_json
from world_model.tests.test_contracts import npy_bytes

UNSUPPLIED = object()


class CompletionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="completion fixture ü ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "terrain.npy").write_bytes(npy_bytes())
        (self.root / "qa.json").write_text('{"_meta":"synthetic evidence","finite":true}', encoding="utf-8")
        self.contract_doc = {
            "schema": "stage-contract-v1", "_meta": "synthetic fixture only",
            "world_id": "fixture-world", "release_id": "r1", "generation_id": "tile-01", "stage_id": "terrain",
            "dependencies": {"inputs": {"map": "1" * 64}, "code": {"producer": "2" * 64},
                             "configuration": {"world": "3" * 64}, "geometry": {"grid": "4" * 64},
                             "controls": {"ridge": "5" * 64}, "parameters": {"amplitude_m": 20.0},
                             "seeds": {"terrain": 7}, "environment": {"python": "fixture-runtime"}},
            "expected_outputs": ["terrain.npy", "qa.json"],
            "expected_array_headers": {"terrain.npy": array_headers(self.root / "terrain.npy", max_payload_bytes=100)},
            "required_gates": ["finite"],
        }
        self.expected = StageContract.from_dict(self.contract_doc)
        self.record = {"schema": "stage-completion-v1", "_meta": "synthetic completion fixture",
                       "world_id": "fixture-world", "release_id": "r1", "generation_id": "tile-01", "stage_id": "terrain",
                       "dependency_signature": self.expected.signature, "status": "COMPUTED",
                       "artifacts": [{"path": name, **file_identity(self.root / name)} for name in self.contract_doc["expected_outputs"]],
                       "gates": {"finite": {"passed": True, "evidence": "qa.json"}}}

    def verdict(self, record=UNSUPPLIED, expected=None):
        return validate_completion(self.record if record is UNSUPPLIED else record,
                                   self.expected if expected is None else expected,
                                   self.root, max_payload_bytes=100)

    def test_positive_record_checks_artifacts_without_author_acceptance(self):
        result = self.verdict()
        self.assertTrue(result["record_valid"])
        self.assertTrue(result["may_advance"])
        self.assertFalse(result["author_accepted"])

    def test_original_false_success_paths_refused_without_crashes(self):
        malformed = [{"status": "COMPLETE"}, [], None, "done"]
        for alteration in ({"schema": "future"}, {"gates": []}, {"gates": {"finite": "FAIL"}},
                           {"gates": {}}, {"artifacts": []}, {"dependency_signature": ""}):
            malformed.append({**self.record, **alteration})
        for record in malformed:
            with self.subTest(record=record):
                result = self.verdict(record)
                self.assertFalse(result["record_valid"])
                self.assertFalse(result["may_advance"])
                self.assertTrue(result["reasons"])

    def test_every_declared_dependency_group_invalidates_reuse(self):
        for key in self.contract_doc["dependencies"]:
            doc = deepcopy(self.contract_doc)
            if key == "parameters":
                doc["dependencies"][key]["amplitude_m"] = 21.0
            elif key == "seeds":
                doc["dependencies"][key]["terrain"] = 8
            elif key == "environment":
                doc["dependencies"][key]["python"] = "changed-runtime"
            else:
                name = next(iter(doc["dependencies"][key]))
                doc["dependencies"][key][name] = "f" * 64
            with self.subTest(group=key):
                self.assertFalse(self.verdict(expected=StageContract.from_dict(doc))["computation_reusable"])

    def test_world_release_generation_and_stage_identity_prevent_cross_reuse(self):
        for key in ("world_id", "release_id", "generation_id", "stage_id"):
            self.assertFalse(self.verdict({**self.record, key: "other"})["may_advance"])

    def test_failed_qa_retains_computation_and_stops_dependents(self):
        record = deepcopy(self.record)
        record["status"] = "COMPUTED_FAILED_QA"
        record["gates"]["finite"]["passed"] = False
        result = self.verdict(record)
        self.assertTrue(result["record_valid"])
        self.assertTrue(result["computation_reusable"])
        self.assertFalse(result["may_advance"])
        record["status"] = "COMPUTED"
        self.assertFalse(self.verdict(record)["record_valid"])

    def test_failure_strings_numbers_null_and_wrong_gate_evidence_refused(self):
        for value in ("PASS", "FAIL", 1, 0, None, [], {}):
            record = deepcopy(self.record)
            record["gates"]["finite"]["passed"] = value
            self.assertFalse(self.verdict(record)["record_valid"])
        record = deepcopy(self.record)
        record["gates"]["finite"]["evidence"] = "missing.json"
        self.assertFalse(self.verdict(record)["record_valid"])

    def test_deleted_corrupted_and_duplicate_artifacts_refused(self):
        record = deepcopy(self.record)
        record["artifacts"][1] = record["artifacts"][0]
        self.assertFalse(self.verdict(record)["record_valid"])
        (self.root / "terrain.npy").write_bytes(b"corrupt")
        self.assertFalse(self.verdict()["record_valid"])
        (self.root / "terrain.npy").unlink()
        self.assertFalse(self.verdict()["record_valid"])

    def test_reshaped_array_cannot_pass_with_updated_hash_only(self):
        (self.root / "terrain.npy").write_bytes(npy_bytes(shape=(3, 2)))
        record = deepcopy(self.record)
        record["artifacts"][0].update(file_identity(self.root / "terrain.npy"))
        result = self.verdict(record)
        self.assertFalse(result["record_valid"])
        self.assertIn("wrong grid", result["reasons"][0])

    def test_output_escape_refused_even_with_a_matching_hash(self):
        doc = deepcopy(self.contract_doc)
        doc["expected_outputs"][1] = "../outside.json"
        with self.assertRaises(ContractError):
            StageContract.from_dict(doc)
        record = deepcopy(self.record)
        record["artifacts"][1]["path"] = "../outside.json"
        self.assertFalse(self.verdict(record)["record_valid"])

    def test_missing_code_config_inputs_or_required_gates_refused(self):
        for name in ("inputs", "code", "configuration"):
            doc = deepcopy(self.contract_doc)
            doc["dependencies"][name] = {}
            with self.assertRaises(ContractError):
                StageContract.from_dict(doc)
        for key in ("expected_outputs", "required_gates"):
            doc = deepcopy(self.contract_doc)
            doc[key] = []
            with self.assertRaises(ContractError):
                StageContract.from_dict(doc)

    def test_expected_contract_is_not_mutated_by_original_document(self):
        signature = self.expected.signature
        self.contract_doc["dependencies"]["seeds"]["terrain"] = 999
        self.assertEqual(self.expected.signature, signature)
        self.assertEqual(self.expected.as_dict()["dependencies"]["seeds"]["terrain"], 7)

    def test_completion_publication_is_exclusive_and_reads_back(self):
        target = self.root / "COMPLETE.json"
        result = publish_completion(target, self.record, self.expected, self.root, max_payload_bytes=100)
        self.assertTrue(result["may_advance"])
        self.assertEqual(load_json(target), self.record)
        with self.assertRaises(FileExistsError):
            publish_completion(target, self.record, self.expected, self.root, max_payload_bytes=100)
        self.assertEqual(load_json(target), self.record)

    def test_malformed_record_never_publishes_a_marker(self):
        target = self.root / "COMPLETE.json"
        with self.assertRaises(ContractError):
            publish_completion(target, {"status": "COMPLETE"}, self.expected, self.root, max_payload_bytes=100)
        self.assertFalse(target.exists())

    def test_publication_cannot_escape_the_artifact_root(self):
        target = self.root.parent / (self.root.name + "-outside.json")
        with self.assertRaises(ContractError):
            publish_completion(target, self.record, self.expected, self.root, max_payload_bytes=100)
        self.assertFalse(target.exists())

    def test_wrong_expected_header_and_excessive_contract_size_refused(self):
        doc = deepcopy(self.contract_doc)
        doc["expected_array_headers"]["terrain.npy"][0]["payload_bytes"] = 999
        with self.assertRaises(ContractError):
            StageContract.from_dict(doc)
        doc = deepcopy(self.contract_doc)
        doc["required_gates"] = [f"gate-{n}" for n in range(129)]
        with self.assertRaises(ContractError):
            StageContract.from_dict(doc)

    def test_leftover_temp_file_is_not_completion(self):
        (self.root / "COMPLETE.json.tmp").write_text(json.dumps(self.record), encoding="utf-8")
        self.assertFalse((self.root / "COMPLETE.json").exists())
        self.assertFalse(self.verdict({"status": "COMPLETE"})["record_valid"])


if __name__ == "__main__":
    unittest.main()
