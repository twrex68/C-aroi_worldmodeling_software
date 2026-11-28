from dataclasses import asdict, replace
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from world_model.checkpoint import CheckpointStore
from world_model.completion import StageContract
from world_model.contracts import ContractError, exact_keys
from world_model.safe_io import file_identity, load_json, write_new_json
from world_model.supervisor import JobLimits, directory_usage, run_stage, verify_dependencies
from world_model.windows_job import ExclusiveRunLock, checked, kernel

PACKAGE = Path(__file__).resolve().parents[1]
WORKER = PACKAGE / "tools/checkpoint_worker_v1.py"
CONTROLLER = PACKAGE / "tools/run_supervisor_fixture_v1.py"
OBSERVATIONS = []


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        if os.name != "nt":
            self.skipTest("Actual Windows Job Object proofs require Windows")
        self.temporary = tempfile.TemporaryDirectory(prefix="world-model-試験- ")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        assets = self.base / "assets"
        assets.mkdir()
        self.input = assets / "input.json"
        self.configuration = {"chunks": 12, "seed": 7, "qa_passed": True}
        # The shared wall limit only bounds a hung fixture; it is not under test here. Twelve fsynced checkpoint
        # commits exceeded 5 s on a slow hosted Windows runner (PR #1, run 42414545220, phase commit_flushed:
        # TIME_LIMIT). Timeout behaviour is tested separately with an explicit 1.2 s limit.
        self.limits = JobLimits(memory_bytes=128 * 1024 * 1024, output_bytes=2 * 1024 * 1024, wall_seconds=30)
        write_new_json(self.input, self.configuration)
        for name in ("policy", "geometry", "controls"):
            write_new_json(assets / f"{name}.json", {"schema": "synthetic-fixture-v1", "kind": name})
        self.roots = {"assets": assets, "code": PACKAGE.parent, "runtime": Path(sys.executable).parent}
        self.bindings = {group: {} for group in ("inputs", "code", "configuration", "geometry", "controls")}
        dependencies = {group: {} for group in self.bindings}
        for group, name in (("inputs", "input"), ("configuration", "policy"), ("geometry", "geometry"), ("controls", "controls")):
            key = f"fixture.{name}"
            self.bindings[group][key] = {"root": "assets", "path": f"{name}.json"}
            dependencies[group][key] = file_identity(assets / f"{name}.json")["sha256"]
        for index, path in enumerate(sorted(PACKAGE.glob("*.py")) + [WORKER, CONTROLLER]):
            key = f"source.{index}"
            self.bindings["code"][key] = {"root": "code", "path": path.relative_to(PACKAGE.parent).as_posix()}
            dependencies["code"][key] = file_identity(path)["sha256"]
        # A standard Windows venv keeps its launcher in Scripts, while the
        # interpreter DLL remains in the base installation. Bind both files.
        runtime_dll = Path(sys.base_prefix) / f"python{sys.version_info.major}{sys.version_info.minor}.dll"
        self.roots["runtime-dll"] = runtime_dll.parent
        for path in (Path(sys.executable), runtime_dll):
            key = "runtime." + path.name.replace(".", "-")
            root_key = "runtime-dll" if path == runtime_dll else "runtime"
            self.bindings["code"][key] = {"root": root_key, "path": path.name}
            dependencies["code"][key] = file_identity(path)["sha256"]
        dependencies.update(parameters={"chunks": 12}, seeds={"worker": 7}, environment={"python": sys.version, "platform": platform.platform()})
        self.document = {"schema": "stage-contract-v1", "_meta": "Synthetic supervisor mechanics only",
                         "world_id": "supervisor-fixture", "release_id": "fixture-release-v1", "generation_id": "fixture-v1",
                         "stage_id": "chunked-worker", "dependencies": dependencies,
                         "expected_outputs": ["result.json", "qa.json"], "expected_array_headers": {}, "required_gates": ["fixture_correct"]}
        self.expected = StageContract.from_dict(self.document)
        self.original_inputs = {p.name: {**file_identity(p), "content": p.read_text(encoding="utf-8")}
                                for p in assets.glob("*.json")}

    def gates(self, artifacts):
        result, qa = load_json(artifacts / "result.json"), load_json(artifacts / "qa.json")
        expected_total = sum((7 + i) ** 2 for i in range(1, 13))  # independent reference, worker increments checkpoints
        exact_keys(result, {"schema", "chunks", "total"}, "fixture_result")
        exact_keys(qa, {"schema", "passed"}, "fixture_qa")
        if type(qa["passed"]) is not bool:
            raise ContractError("Fixture gate must be an actual boolean")
        passed = result == {"schema": "fixture-result-v1", "chunks": 12, "total": expected_total} and qa["passed"]
        return {"fixture_correct": {"passed": passed, "evidence": "qa.json"}}

    def run_worker(self, root, mode="normal", fault=None, cancel=None, limits=None):
        command = [sys.executable, "-B", str(WORKER), "--root", str(root), "--input", str(self.input), "--mode", mode]
        if fault:
            command += ["--fault-phase", fault]
        result = run_stage(command, root, self.expected, bindings=self.bindings, dependency_roots=self.roots,
                           limits=limits or self.limits, gate_reader=self.gates, cancel_requested=cancel)
        evidence = {"case": self.id(), "mode": mode, "fault": fault, "result": result, "limits": asdict(limits or self.limits)}
        evidence.update(stage_contract=self.expected.as_dict(), dependency_bindings=self.bindings, synthetic_inputs=self.original_inputs)
        for name in ("worker_diagnostic.json", "worker_error.txt"):
            path = root / name
            if path.exists():
                evidence[name] = path.read_text(encoding="utf-8")[:65536]
        OBSERVATIONS.append(evidence)
        return result

    def test_success_reuse_and_independent_output_reference(self):
        root = self.base / "normal"
        result = self.run_worker(root)
        self.assertEqual(result["state"], "COMPUTED", result)
        self.assertTrue(result["completion"]["may_advance"])
        self.assertLessEqual(result["accounting"]["sampled_peak_private_bytes"], self.limits.memory_bytes)
        self.assertEqual(result["accounting"]["active_processes"], 0)
        reused = self.run_worker(root)
        self.assertEqual(reused["state"], "REUSED")
        self.assertEqual(len(list((root / "attempts").glob("*-start.json"))), 1)

    def test_zero_exit_with_failed_qa_does_not_advance_or_relaunch(self):
        self.configuration["qa_passed"] = False
        self.input.write_text(__import__("json").dumps(self.configuration), encoding="utf-8")
        self.document["dependencies"]["inputs"]["fixture.input"] = file_identity(self.input)["sha256"]
        self.expected = StageContract.from_dict(self.document)
        root = self.base / "red-qa"
        result = self.run_worker(root)
        self.assertEqual(result["exit_code"], 0, result)
        self.assertEqual(result["state"], "COMPUTED_FAILED_QA", result)
        self.assertFalse(result["completion"]["may_advance"])
        self.assertTrue(result["completion"]["computation_reusable"])
        self.assertEqual(self.run_worker(root)["state"], "REUSED")

    def test_forced_kill_at_four_publication_boundaries_resumes_exactly(self):
        reference = self.base / "reference"
        self.assertEqual(self.run_worker(reference)["state"], "COMPUTED")
        identity = file_identity(reference / "artifacts/result.json")
        for phase in ("blob_flushed", "blob_published", "commit_flushed", "commit_published"):
            with self.subTest(phase=phase):
                root = self.base / phase
                interrupted = self.run_worker(root, fault=phase, cancel=lambda: (root / "fault_ready.json").exists())
                self.assertEqual(interrupted["state"], "CANCELLED", interrupted)
                store = CheckpointStore(root / "checkpoints", self.expected.signature, max_blob_bytes=64, max_entries=32)
                committed = len(store.recover())
                self.assertEqual(committed, 1 if phase == "commit_published" else 0)
                self.assertFalse((root / "artifacts/completion.json").exists())
                resumed = self.run_worker(root)
                self.assertEqual(resumed["state"], "COMPUTED", resumed)
                self.assertEqual(file_identity(root / "artifacts/result.json"), identity)
                OBSERVATIONS.append({"case": self.id(), "phase": phase, "verified_predecessor_chunks": committed,
                                     "resumed_chunks": len(store.recover()), "reference_output": identity, "bit_exact": True})

    def test_corrupt_checkpoint_stops_without_overwriting_it(self):
        root = self.base / "corrupt"
        self.assertEqual(self.run_worker(root, fault="commit_published", cancel=lambda: (root / "fault_ready.json").exists())["state"], "CANCELLED")
        store = CheckpointStore(root / "checkpoints", self.expected.signature, max_blob_bytes=64)
        record = store.recover()[0]
        path = store.root / record["blob"]["path"]
        path.write_bytes(b"corrupt fixture")
        identity = file_identity(path)
        result = self.run_worker(root)
        self.assertEqual(result["state"], "WORKER_FAILURE", result)
        self.assertIn("Checkpoint blob changed or is corrupt", (root / "worker_error.txt").read_text())
        self.assertEqual(file_identity(path), identity)
        self.assertFalse((root / "artifacts/completion.json").exists())
        with self.assertRaises(ContractError):
            self.run_worker(root)

    def test_kernel_memory_limit_applies_to_root_and_child(self):
        for mode in ("memory", "child-memory"):
            with self.subTest(mode=mode):
                root = self.base / mode
                result = self.run_worker(root, mode)
                self.assertEqual(result["state"], "WORKER_FAILURE", result)
                self.assertEqual(result["exit_code"], 75, result)
                self.assertEqual(load_json(root / "worker_diagnostic.json")["kind"], "memory_refused")
                self.assertEqual(result["accounting"]["applied_memory_limit_bytes"], self.limits.memory_bytes)
                self.assertTrue(result["accounting"]["applied_limit_flags"] & 0x200)
                self.assertLessEqual(result["accounting"]["sampled_peak_private_bytes"], self.limits.memory_bytes)
                if mode == "child-memory":
                    self.assertGreaterEqual(result["accounting"]["total_processes"], 2)

    def test_below_limit_allocation_succeeds_and_does_not_fake_model_completion(self):
        root = self.base / "memory-allowed"
        result = self.run_worker(root, "memory-allowed")
        self.assertEqual(result["exit_code"], 0, result)
        self.assertEqual(load_json(root / "worker_diagnostic.json")["kind"], "memory_allowed")
        self.assertGreaterEqual(result["accounting"]["sampled_peak_private_bytes"], 64 * 1024 * 1024)
        self.assertLessEqual(result["accounting"]["sampled_peak_private_bytes"], self.limits.memory_bytes)
        self.assertEqual(result["state"], "VALIDATION_FAILURE")
        self.assertFalse((root / "artifacts/completion.json").exists())

    def test_wall_timeout_terminates_every_owned_process(self):
        root = self.base / "timeout"
        result = self.run_worker(root, "tree", limits=replace(self.limits, wall_seconds=1.2))
        self.assertEqual(result["state"], "TIME_LIMIT", result)
        self.assertGreaterEqual(result["accounting"]["total_processes"], 2)
        self.assertEqual(result["accounting"]["active_processes"], 0)

    def test_disk_and_process_caps_stop_owned_workers(self):
        root = self.base / "disk"
        result = self.run_worker(root, "disk", limits=replace(self.limits, output_bytes=64 * 1024))
        self.assertEqual(result["state"], "DISK_LIMIT", result)
        self.assertEqual(result["accounting"]["active_processes"], 0)
        self.assertLess(result["logical_work_bytes"], 2 * 1024 * 1024)
        root = self.base / "process-cap"
        result = self.run_worker(root, "tree", limits=replace(self.limits, process_limit=1))
        self.assertEqual(result["state"], "WORKER_FAILURE", result)
        self.assertFalse((root / "child_ready.json").exists())

    def test_child_failure_propagates_and_deterministic_retry_is_refused(self):
        root = self.base / "child-failure"
        result = self.run_worker(root, "child-failure")
        self.assertEqual(result["state"], "WORKER_FAILURE", result)
        self.assertEqual(result["exit_code"], 66)
        with self.assertRaises(ContractError):
            self.run_worker(root, "child-failure")

    def test_persistent_attempt_cap_and_exclusive_launch_lock(self):
        root = self.base / "attempt-cap"
        limits = replace(self.limits, max_attempts=2)
        for _ in range(2):
            self.assertEqual(self.run_worker(root, "tree", cancel=lambda: True, limits=limits)["state"], "CANCELLED")
        with self.assertRaises(ContractError):
            self.run_worker(root, limits=limits)
        with ExclusiveRunLock(self.base / "one.lock"):
            with self.assertRaises(OSError):
                with ExclusiveRunLock(self.base / "one.lock"):
                    self.fail("Concurrent owner acquired the lock")
        with ExclusiveRunLock(self.base / "one.lock"):
            pass  # a pathname left after release is not a stale ownership lock

    def test_actual_file_dependency_changes_and_missing_bindings_refused(self):
        import copy
        bad = copy.deepcopy(self.bindings)
        bad["geometry"].clear()
        with self.assertRaises(ContractError):
            verify_dependencies(self.expected, bad, self.roots)
        policy = self.roots["assets"] / "policy.json"
        policy.write_text('{"changed":true}', encoding="utf-8")
        with self.assertRaises(ContractError):
            self.run_worker(self.base / "stale")
        self.assertFalse((self.base / "stale/attempts").exists())

    def test_unsigned_executable_and_malformed_gate_adapter_refused(self):
        import copy
        document, bindings = copy.deepcopy(self.document), copy.deepcopy(self.bindings)
        executable_key = "runtime." + Path(sys.executable).name.replace(".", "-")
        del document["dependencies"]["code"][executable_key]
        del bindings["code"][executable_key]
        expected = StageContract.from_dict(document)
        root = self.base / "unsigned"
        with self.assertRaises(ContractError):
            run_stage([sys.executable, "-B", str(WORKER)], root, expected, bindings=bindings,
                      dependency_roots=self.roots, limits=self.limits, gate_reader=self.gates)
        self.assertFalse((root / "attempts").exists())
        root = self.base / "bad-gate-adapter"
        command = [sys.executable, "-B", str(WORKER), "--root", str(root), "--input", str(self.input)]
        result = run_stage(command, root, self.expected, bindings=self.bindings, dependency_roots=self.roots,
                           limits=self.limits, gate_reader=lambda _: None)
        OBSERVATIONS.append({"case": self.id(), "result": result, "malformed_adapter_refused": True})
        self.assertEqual(result["state"], "VALIDATION_FAILURE", result)
        self.assertFalse((root / "artifacts/completion.json").exists())

    def test_dependency_mutation_during_execution_refuses_completion(self):
        root = self.base / "changed-during-run"
        changed = False
        def mutate():
            nonlocal changed
            if not changed:
                (self.roots["assets"] / "policy.json").write_text('{"changed":true}', encoding="utf-8")
                changed = True
            return False
        result = self.run_worker(root, cancel=mutate)
        self.assertEqual(result["state"], "VALIDATION_FAILURE", result)
        self.assertIn("Changed dependency", result["reason"])
        self.assertFalse((root / "artifacts/completion.json").exists())

    def test_controller_reports_failed_worker_without_masking_cause(self):
        root = self.base / "controller-failure"
        plan = self.base / "failed-controller-plan.json"
        write_new_json(plan, {"contract": self.document, "bindings": self.bindings,
                              "roots": {k: str(v) for k, v in self.roots.items()}, "input": str(self.input),
                              "mode": "child-failure", "limits": asdict(self.limits)})
        controller = subprocess.run([sys.executable, "-B", str(CONTROLLER), "--plan", str(plan), "--root", str(root)],
                                    capture_output=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
        result = load_json(root / "attempts/001-end.json")
        self.assertEqual(result["state"], "WORKER_FAILURE", result)
        self.assertEqual(result["exit_code"], 66, result)
        self.assertIsNone(result["completion"])
        self.assertEqual(controller.returncode, 1)
        self.assertEqual(controller.stderr, b"", controller.stderr.decode(errors="replace"))

    def test_supervisor_death_kills_children_and_unlocks_verified_restart(self):
        root = self.base / "controller-death"
        plan = self.base / "controller-plan.json"
        write_new_json(plan, {"contract": self.document, "bindings": self.bindings,
                              "roots": {k: str(v) for k, v in self.roots.items()}, "input": str(self.input),
                              "mode": "tree", "limits": asdict(self.limits)})
        controller = subprocess.Popen([sys.executable, "-B", str(CONTROLLER), "--plan", str(plan), "--root", str(root)],
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
        api, witnesses = kernel(), []
        try:
            until = time.monotonic() + 4
            while not (root / "tree_ready.json").exists() and controller.poll() is None and time.monotonic() < until:
                time.sleep(0.01)
            if not (root / "tree_ready.json").exists():
                # Retain the cause before TemporaryDirectory cleanup. In the
                # nested venv launch regression this was WinError 1816, not a
                # slow start; extending the four-second wait cannot fix it.
                if controller.poll() is None:
                    controller.kill()
                stdout, stderr = controller.communicate(timeout=3)
                diagnostics = {"stdout": stdout.decode(errors="replace"),
                               "stderr": stderr.decode(errors="replace"),
                               "controller_exit": controller.returncode}
                for name in ("attempts/001-end.json", "worker_error.txt", "worker_diagnostic.json"):
                    path = root / name
                    if path.is_file():
                        diagnostics[name] = path.read_text(encoding="utf-8")[:65536]
                OBSERVATIONS.append({"case": self.id(), "startup_failure": diagnostics})
                self.fail(f"Controller/child did not start: {diagnostics!r}")
            ready = load_json(root / "tree_ready.json")
            for pid in (ready["pid"], ready["child_pid"]):
                witnesses.append(checked(api.OpenProcess(0x100000 | 0x1000, False, pid)))
            controller.kill()  # this test's owned controller handle only
            controller.wait(timeout=3)
            signalled = [api.WaitForSingleObject(handle, 5000) == 0 for handle in witnesses]
            OBSERVATIONS.append({"case": self.id(), "controller_exit": controller.returncode,
                                 "owned_worker_and_child_stopped": signalled, "unfinished_attempt_retained": True})
            self.assertEqual(signalled, [True, True])
            self.assertFalse((root / "attempts/001-end.json").exists())
            self.assertEqual(self.run_worker(root)["state"], "COMPUTED")
        finally:
            if controller.poll() is None:
                controller.kill()
            controller.communicate(timeout=3)
            for handle in witnesses:
                api.CloseHandle(handle)

    def test_expired_temporary_directory_between_usage_samples(self):
        assets = self.roots["assets"]
        staging = assets / "temporary"
        staging.mkdir()
        expected = sum(p.stat().st_size for p in assets.iterdir() if p.is_file())
        scandir = os.scandir

        def retire_on_visit(directory):
            if Path(directory) == staging:
                staging.rmdir()
            return scandir(directory)

        with patch("world_model.supervisor.os.scandir", side_effect=retire_on_visit):
            self.assertEqual(directory_usage(assets, max_files=4096), expected)

    def test_file_counts_are_audit_only_and_bad_byte_limits_refused(self):
        with self.assertRaises(ContractError):
            JobLimits(memory_bytes=True, output_bytes=1, wall_seconds=1)
        assets = self.roots["assets"]
        for index in range(4097):
            (assets / f"sample_{index}.bin").write_bytes(b"x")
        expected = sum(p.stat().st_size for p in assets.iterdir())
        self.assertEqual(directory_usage(assets, max_files=1), expected)
        self.assertEqual(directory_usage(assets, max_files=4096), expected)
