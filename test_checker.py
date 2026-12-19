import json
from pathlib import Path
import unittest

from checker import check_grounding

POLICY = "Returns are accepted within 5 days of delivery."


class GroundingTests(unittest.TestCase):
    def test_roles(self):
        policy = "Sellers reimburse buyers."
        for claim, expected in [("Buyers reimburse sellers.", "UNSUPPORTED"),
                                ("Buyers are reimbursed by sellers.", "SUPPORTED")]:
            self.assertEqual(check_grounding(policy, claim)[0]["verdict"], expected)

    def test_multiple_restrictions(self):
        policy = "Customers can return unopened products within 5 days of delivery with a valid receipt."
        row = check_grounding(policy, "Customers can return products within 5 days.")[0]
        self.assertEqual(row["verdict"], "PARTIALLY_SUPPORTED")
        for term in ("unopened", "delivery", "receipt"):
            self.assertIn(term, row["reason"])

    def test_leading_condition(self):
        row = check_grounding("If unopened, returns are allowed.", "Returns are permitted.")[0]
        self.assertEqual(row["verdict"], "PARTIALLY_SUPPORTED")

    def test_contracted_negative(self):
        row = check_grounding("Customers can't return products.", "Customers can return products.")[0]
        self.assertEqual(row["verdict"], "CONTRADICTED")

    def test_examples(self):
        cases = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["name"]):
                rows = check_grounding(case["reference"], case["answer"])
                self.assertEqual([r["verdict"] for r in rows], case["expected"])

    def test_missing_anchor(self):
        row = check_grounding(POLICY, "Returns are accepted within five days.")[0]
        self.assertEqual(row["verdict"], "PARTIALLY_SUPPORTED")
        self.assertIn("delivery", row["reason"])

    def test_different_anchor(self):
        claim = POLICY.replace("delivery", "purchase")
        self.assertEqual(check_grounding(POLICY, claim)[0]["verdict"], "UNSUPPORTED")

    def test_no_cross_sentence_matching(self):
        policy = POLICY + " Refunds are processed within 10 days of delivery."
        row = check_grounding(policy, POLICY.replace("5", "10"))[0]
        self.assertEqual(row["verdict"], "CONTRADICTED")
        self.assertEqual(row["evidence"], POLICY)

    def test_added_perk(self):
        row = check_grounding(POLICY, "Returns are accepted with free pickup.")[0]
        self.assertEqual(row["verdict"], "UNSUPPORTED")

    def test_compound_answer(self):
        rows = check_grounding(POLICY, "Returns are accepted and shipping is free.")
        self.assertEqual([r["verdict"] for r in rows], ["PARTIALLY_SUPPORTED", "UNSUPPORTED"])

    def test_empty_reference(self):
        self.assertEqual(check_grounding("", POLICY)[0]["verdict"], "UNSUPPORTED")

    def test_empty_answer(self):
        with self.assertRaises(ValueError):
            check_grounding(POLICY, " ")
