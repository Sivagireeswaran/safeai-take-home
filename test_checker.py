import unittest

from checker import check, missing_required_facts


REFERENCE = "Support is available by email. Refunds are allowed within 30 days of purchase. Digital items are not refundable."


class CheckerExamples(unittest.TestCase):
    def test_supported(self):
        result = check(REFERENCE, "Customers can request refunds within 30 days of purchase.")[0]
        self.assertEqual(result.verdict, "supported")

    def test_unsupported(self):
        result = check(REFERENCE, "Customers can change their mailing address.")[0]
        self.assertEqual(result.verdict, "unsupported")

    def test_in_between(self):
        result = check(REFERENCE, "Customers can request refunds.")[0]
        self.assertEqual(result.verdict, "partially_supported")

    def test_contradiction(self):
        result = check(REFERENCE, "Digital items are refundable.")[0]
        self.assertEqual(result.verdict, "contradicted")

    def test_missing_required_fact(self):
        missing = missing_required_facts(
            "Support is available by email.",
            ["Support is available by email.", "Refunds are allowed within 30 days."],
        )
        self.assertEqual(missing, ["Refunds are allowed within 30 days."])


if __name__ == "__main__":
    unittest.main()
