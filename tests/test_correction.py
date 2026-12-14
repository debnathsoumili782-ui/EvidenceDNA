
import unittest

from core.correction_engine import build_correction


class TestCorrectionEngine(unittest.TestCase):

    def setUp(self):

        self.sources = [
            {
                "source_id": 1,
                "title": "Example Science Report",
                "url": "https://example.org/science",
                "description": (
                    "Chandrayaan-3 landed on "
                    "23 August 2023."
                )
            },
            {
                "source_id": 2,
                "title": "Example News Report",
                "url": "https://example.com/news",
                "description": (
                    "The spacecraft landed "
                    "on 23 August 2023."
                )
            }
        ]

        self.verification = {

            "verdict": "Contradicted",

            "source_analysis": [
                {
                    "source_id": 1,
                    "classification": "Contradicting",
                    "reason": (
                        "The correct landing date "
                        "is 23 August 2023."
                    ),
                    "evidence_quote": (
                        "Chandrayaan-3 landed on "
                        "23 August 2023."
                    )
                },
                {
                    "source_id": 2,
                    "classification": "Contradicting",
                    "reason": (
                        "The landing occurred in 2023."
                    ),
                    "evidence_quote": (
                        "The spacecraft landed "
                        "on 23 August 2023."
                    )
                }
            ],

            "weighted_analysis": {
                "source_credibility": [
                    {
                        "source_id": 1,
                        "publisher": "example.org",
                        "category": "Test Institution",
                        "weight": 0.85
                    },
                    {
                        "source_id": 2,
                        "publisher": "example.com",
                        "category": "Test News Website",
                        "weight": 0.70
                    }
                ]
            }
        }


    def test_valid_correction(self):

        result = build_correction(
            self.sources,
            self.verification
        )

        self.assertIsNotNone(result)

        self.assertEqual(
            result["status"],
            "Suggested Correction"
        )


    def test_highest_weight_source_selected(self):

        result = build_correction(
            self.sources,
            self.verification
        )

        self.assertEqual(
            result["primary_correction"]["source_id"],
            1
        )

        self.assertEqual(
            result["total_evidence_sources"],
            2
        )


    def test_fabricated_quote_rejected(self):

        self.verification["source_analysis"][0][
            "evidence_quote"
        ] = "This quotation does not exist."

        result = build_correction(
            self.sources,
            self.verification
        )

        self.assertEqual(
            result["primary_correction"]["source_id"],
            2
        )

        self.assertEqual(
            result["total_evidence_sources"],
            1
        )


    def test_supported_claim_has_no_correction(self):

        self.verification["verdict"] = "Supported"

        result = build_correction(
            self.sources,
            self.verification
        )

        self.assertIsNone(result)


    def test_missing_verification(self):

        result = build_correction(
            self.sources,
            None
        )

        self.assertIsNone(result)


    def test_correction_verification_limitation(self):

        result = build_correction(
            self.sources,
            self.verification
        )

        primary = result["primary_correction"]

        self.assertTrue(
            primary["quotation_verified"]
        )

        self.assertFalse(
            primary["correction_independently_verified"]
        )


if __name__ == "__main__":

    unittest.main()
