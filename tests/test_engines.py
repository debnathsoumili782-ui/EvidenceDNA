
import unittest

from core.article_extraction import (
    build_article_fields,
    quote_in_evidence
)

from core.source_independence import (
    calculate_similarity,
    analyze_independence
)

from core.credibility_engine import (
    calculate_weighted_verdict
)

from core.origin_tracing import (
    parse_publication_date
)

from core.mutation_detection import (
    extract_dates,
    compare_quantities,
    compare_evidence
)


TEST_TEXT = (
    "India gained independence from British rule "
    "on 15 August 1947. This historic event marked "
    "the end of colonial administration and "
    "the beginning of a new era."
)


# =====================================
# ARTICLE EXTRACTION TESTS
# =====================================

class TestArticleExtraction(unittest.TestCase):

    def test_article_hash(self):

        result = build_article_fields(TEST_TEXT)

        self.assertEqual(
            len(result["article_hash"]), 64
        )

        self.assertEqual(
            result["extraction_status"],
            "Extracted"
        )


    def test_identical_article_hash(self):

        first = build_article_fields(TEST_TEXT)

        second = build_article_fields(TEST_TEXT)

        self.assertEqual(

            first["article_hash"],

            second["article_hash"]

        )


    def test_missing_article(self):

        result = build_article_fields(None)

        self.assertEqual(

            result["extraction_status"],

            "Snippet Only"

        )


    def test_valid_evidence_quote(self):

        source = {

            "description": "Astronomy",

            "article_text": "The Sun is a star."

        }

        self.assertTrue(

            quote_in_evidence(

                source,

                "The Sun is a star"

            )

        )


    def test_fabricated_evidence_quote(self):

        source = {

            "description": "The Sun is a star."

        }

        self.assertFalse(

            quote_in_evidence(

                source,

                "The Sun is a planet."

            )

        )


# =====================================
# SOURCE INDEPENDENCE TESTS
# =====================================

class TestSourceIndependence(unittest.TestCase):

    def test_identical_content(self):

        self.assertEqual(

            calculate_similarity(
                TEST_TEXT,
                TEST_TEXT
            ),

            1.0

        )


    def test_short_content(self):

        self.assertEqual(

            calculate_similarity(

                TEST_TEXT,

                "Unrelated short sentence."

            ),

            0.0

        )


    def test_cross_publisher_grouping(self):

        sources = [

            {
                "source_id": 1,
                "description": TEST_TEXT
            },

            {
                "source_id": 2,
                "description": TEST_TEXT
            }

        ]

        profiles = {

            1: {"publisher": "example-a.com"},

            2: {"publisher": "example-b.com"}

        }

        output = analyze_independence(
            sources,
            profiles
        )

        self.assertEqual(

            output["evidence_group_count"], 1

        )

        self.assertEqual(

            len(output["similar_pairs"]), 1

        )


    def test_duplicate_evidence_not_double_counted(self):

        sources = [

            {

                "source_id": 1,

                "url": "https://en.wikipedia.org/wiki/India",

                "description": TEST_TEXT

            },

            {

                "source_id": 2,

                "url": "https://www.britannica.com/place/India",

                "description": TEST_TEXT

            }

        ]

        assessments = [

            {

                "source_id": source_id,

                "classification": "Supporting",

                "evidence_quote":
                    "India gained independence"

            }

            for source_id in (1, 2)

        ]

        result = calculate_weighted_verdict(

            sources,

            assessments

        )

        self.assertAlmostEqual(

            result["support_score"], 0.65

        )

        self.assertEqual(

            result["verdict"],

            "Insufficient Evidence"

        )


# =====================================
# ORIGIN TRACING TESTS
# =====================================

class TestOriginTracing(unittest.TestCase):

    def test_valid_publication_date(self):

        parsed, status = parse_publication_date(

            "Wed, 23 Aug 2023 12:30:00 GMT"

        )

        self.assertEqual(status, "Available")

        self.assertEqual(

            parsed.isoformat(),

            "2023-08-23"

        )


    def test_unknown_publication_date(self):

        self.assertEqual(

            parse_publication_date(None),

            (None, "Unknown")

        )


    def test_invalid_publication_date(self):

        self.assertEqual(

            parse_publication_date("Invalid date"),

            (None, "Invalid")

        )


    def test_future_publication_date(self):

        self.assertEqual(

            parse_publication_date("2099-01-01"),

            (None, "Invalid")

        )


# =====================================
# MUTATION DETECTION TESTS
# =====================================

class TestMutationDetection(unittest.TestCase):

    def test_date_normalization(self):

        formats = [

            "23 August 2023",

            "August 23, 2023",

            "2023-08-23",

            "23rd August 2023",

            "August 23rd, 2023"

        ]

        for value in formats:

            with self.subTest(value=value):

                self.assertEqual(

                    extract_dates(value),

                    ["2023-08-23"]

                )


    def test_invalid_event_date(self):

        self.assertEqual(

            extract_dates("31 February 2023"),

            []

        )


    def test_numerical_difference(self):

        differences = compare_quantities(

            "The distance was 150 km.",

            "The distance was 250 km."

        )

        self.assertEqual(

            len(differences), 1

        )

        self.assertEqual(

            differences[0]["unit"], "km"

        )


    def test_date_mutation(self):

        first = {

            "source_id": 1,

            "classification": "Supporting",

            "evidence_quote":
                "The spacecraft landed on 23 August 2023."

        }

        second = {

            "source_id": 2,

            "classification": "Contradicting",

            "evidence_quote":
                "The spacecraft landed on 24 August 2023."

        }

        output = compare_evidence(first, second)

        self.assertTrue(output["date_difference"])

        self.assertTrue(

            output["classification_conflict"]

        )

        self.assertFalse(output["mutation_confirmed"])


if __name__ == "__main__":

    unittest.main()
