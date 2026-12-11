import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from goal_card import RUBRIC, candidate_prompt, prompt


class GoalCardTests(unittest.TestCase):
    def test_same_instructions_on_pass_and_loss(self):
        prefix = RUBRIC.read_text(encoding="utf-8-sig").strip() + "\n\n"
        for lost in ([], [123]):
            text = prompt("Refine wall cuts", "finer branching", {"lost_heads": lost})
            self.assertTrue(text.startswith(prefix))
            self.assertEqual(json.loads(text[len(prefix):])["verification"]["lost_heads"], lost)

    def test_card_uses_measured_values_and_excludes_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            claims = json.dumps(dict(protected_kept=["branch","bench"], expect_measured=[dict(measure="bench", candidate=999)])).encode()
            (base/"claims").write_bytes(claims)
            rep = dict(candidate="C-001", claims_sha256=hashlib.sha256(claims).hexdigest(), passed=True,
                       claims_supported=False, lost_heads=[45], unsupported=["bench"],
                       measures=dict(parent=dict(bench=350),candidate=dict(bench=100)))
            (base/"report").write_text(json.dumps(rep))
            c = dict(id="C-001", defect="cuts", visual=dict(verdict="better",note="less repetitive"),
                     claims="claims", verify=dict(report="report"), author=dict(note="SECRET VERDICT"))
            result = candidate_prompt(c,base)
            self.assertNotIn("SECRET VERDICT",result)
            self.assertNotIn("999",result)
            self.assertIn('"candidate": 100',result)
            (base/"claims").write_bytes(claims+b" ")
            with self.assertRaises(ValueError): candidate_prompt(c,base)


class GroundedDecisionTests(unittest.TestCase):
    def setUp(self):
        self.evidence=dict(fixed_ok=True, claims_supported=True, named_heads=23, parent_connected=4,
                           candidate_connected=4, lost_heads=[], bench_parent_m=450,
                           bench_candidate_m=350, bench_minimum_m=350)
        self.reply=dict(disposition="pass",visual_verdict="better",branch_status="held",
                        bench_status="held",bench_parent_m=450,bench_candidate_m=350)

    def decide(self,response,visual="better"):
        from goal_card import grounded_goal, make_card
        return grounded_goal(make_card("Refine cliff cuts",visual,self.evidence),response)

    def test_candidate_and_parent_cannot_be_reversed_even_if_both_hold(self):
        with self.assertRaisesRegex(ValueError,"bench_parent_m"):
            self.decide(dict(self.reply,bench_parent_m=350,bench_candidate_m=450))
        with self.assertRaisesRegex(ValueError,"visual_verdict"):
            self.decide(dict(self.reply,visual_verdict="worse"))

    def test_false_held_bench_blocked_even_for_revise(self):
        self.evidence.update(bench_parent_m=350,bench_candidate_m=50)
        reply=dict(self.reply,disposition="revise",bench_parent_m=350,bench_candidate_m=50)
        with self.assertRaisesRegex(ValueError,"bench_status"):
            self.decide(reply)
        result=self.decide(dict(reply,bench_status="lost"))
        self.assertIn("parent 350 m, candidate 50 m",result["note"])
        self.assertIn("Protected bench: lost",result["note"])

    def test_protection_loss_overrides_visual_gain_and_equal_counts(self):
        self.evidence["lost_heads"]=[439502]
        reply=dict(self.reply,branch_status="lost")
        with self.assertRaisesRegex(ValueError,"requires revise"):
            self.decide(reply)
        result=self.decide(dict(reply,disposition="revise"))
        self.assertIn("439502",result["note"])

    def test_visible_gain_with_supported_checks_can_pass(self):
        result=self.decide(self.reply)
        self.assertEqual(result["disposition"],"pass")
        self.assertIn("candidate 350 m",result["note"])
        with self.assertRaisesRegex(ValueError,"six specified fields"):
            self.decide(dict(self.reply,note="Bench held at 900 m."))

    def test_visual_tie_with_improved_proxy_returns_for_revision(self):
        self.evidence["target_measures"]={"matching_pairs_pct":{"parent":11.32,"candidate":6.96}}
        for proposed in ("pass","unsure","reject","revise"):
            with self.subTest(proposed=proposed):
                response=dict(self.reply,visual_verdict="same",disposition=proposed)
                result=self.decide(response,"same")
                self.assertEqual(result["disposition"],"revise")
                if proposed != "revise":
                    self.assertIn("Reviewer proposed "+proposed,result["note"])

    def test_tie_rule_requires_all_protections_and_an_actual_ranking(self):
        for visual in ("same","cannot_tell"):
            self.evidence["bench_minimum_m"]=None
            response=dict(self.reply,visual_verdict=visual,bench_status="unknown",disposition="unsure")
            self.assertEqual(self.decide(response,visual)["disposition"],"unsure")
        self.evidence["bench_minimum_m"]=350
        response=dict(self.reply,visual_verdict="cannot_tell",disposition="unsure")
        self.assertEqual(self.decide(response,"cannot_tell")["disposition"],"unsure")

    def test_missing_protection_fails_closed(self):
        self.evidence.pop("bench_minimum_m")
        with self.assertRaisesRegex(ValueError,"requires unsure"):
            self.decide(dict(self.reply,bench_status="unknown"))


class BlindRankTests(unittest.TestCase):
    def test_key_order_determines_direction(self):
        from goal_card import decode_visual
        rank=[["B"],["A","C"]]
        verdict,note=decode_visual(["anchor","candidate","parent"],rank,"[B] has smoother walls than [C].")
        self.assertEqual((verdict,note),("better","candidate has smoother walls than parent."))
        self.assertEqual(decode_visual(["anchor","parent","candidate"],rank,"")[0],"worse")
        self.assertEqual(decode_visual(["candidate","anchor","parent"],rank,"")[0],"same")

    def test_refuse_incomplete_or_ambiguous_ranking(self):
        from goal_card import decode_visual
        with self.assertRaises(ValueError):decode_visual(["candidate","parent"],[["A"]],"")
        with self.assertRaises(ValueError):decode_visual(["candidate","parent"],[["A"],["A"]],"")
        with self.assertRaises(ValueError):decode_visual(["candidate","parent"],None,"B was blurry.")
