import unittest

import loop


class AutomaticProgressTests(unittest.TestCase):
    def test_pass_alone_advances_silently_in_automatic_mode(self):
        candidate = {"id": "C-009", "thread": "T-002", "state": "plate",
                     "goal": {"disposition": "pass"}, "automatic_progress": True}
        data = {"candidates": [candidate]}
        self.assertEqual(loop.attention(data), [])
        self.assertNotIn("awaiting", loop.badge(candidate))
        candidate["automatic_progress"] = False
        self.assertEqual(loop.attention(data)[0][0], "C-009")

    def test_uncertainty_and_third_revision_still_surface(self):
        candidate = {"id": "C-011", "thread": "T-002", "state": "plate", "round": 3,
                     "goal": {"disposition": "unsure", "note": "tied evidence"},
                     "automatic_progress": True}
        data = {"candidates": [candidate]}
        self.assertEqual(loop.attention(data)[0][0], "C-011")
        candidate["goal"] = {"disposition": "revise", "best": "C-011"}
        self.assertEqual(loop.attention(data)[0][0], "C-011")

    def test_retrospective_hold_survives_release_and_historical_approval(self):
        from types import SimpleNamespace
        data = {"candidates": [{"id": "C-010", "state": "failed", "lane": "canyon"}],
                "audit_holds": [{"ticket": "C-010", "reason": "False path claims", "affected": ["C-008", "C-009"]}],
                "releases": [{"candidates": 5, "seconds": 4500, "from_index": 1}]}
        self.assertEqual(loop.summary(data)["false_reports"], 2)
        self.assertIn("False path claims", loop.stops(data))
        self.assertEqual(loop.attention(data), [("C-010", "False path claims")])
        with self.assertRaises(SystemExit):
            loop.review_allowed(data, data["candidates"][0])
        loop.cmd_clear(data, SimpleNamespace(words="Restart from the verified source"))
        self.assertEqual(loop.attention(data), [])
        self.assertNotIn("False path claims", loop.stops(data))

    def test_recovery_plate_requires_original_and_parent_checks(self):
        candidate = {"required_verify_checks": ["original", "parent"]}
        for results in ({"parent": True}, {"original": False, "parent": True}):
            with self.assertRaises(SystemExit):
                loop.validate_required_checks(candidate, {"passed": True, "checks": results})
        loop.validate_required_checks(candidate, {"passed": True, "checks": {"parent": True, "original": True}})
        loop.validate_required_checks(candidate, {"passed": False, "checks": {"parent": True, "original": False}})
        loop.validate_required_checks({}, {"passed": True})
