
import unittest

from unittest.mock import patch

from core.multi_source import (
    collect_bilingual_sources
)


class TestMultilingualDiscovery(unittest.TestCase):

    @patch("core.multi_source.collect_sources")
    def test_single_language_search(self, mock_collect):

        mock_collect.return_value = {

            "sources": [],

            "total_sources": 0,

            "errors": []

        }

        result = collect_bilingual_sources(

            "The Sun is a star.",

            "The Sun is a star."

        )

        self.assertEqual(
            mock_collect.call_count,
            1
        )

        self.assertEqual(
            len(result["search_queries"]),
            1
        )


    @patch("core.multi_source.collect_sources")
    def test_bilingual_deduplication(self, mock_collect):

        mock_collect.side_effect = [

            {

                "sources": [

                    {
                        "source_id": 1,
                        "url": "https://example.com/article"
                    }

                ],

                "errors": []

            },

            {

                "sources": [

                    {
                        "source_id": 1,
                        "url": "https://example.com/article"
                    },

                    {
                        "source_id": 2,
                        "url": "https://example.org/bengali"
                    }

                ],

                "errors": []

            }

        ]


        result = collect_bilingual_sources(

            "সূর্য একটি নক্ষত্র।",

            "The Sun is a star."

        )


        self.assertEqual(

            mock_collect.call_count,

            2

        )

        self.assertEqual(

            result["total_sources"],

            2

        )

        self.assertEqual(

            len(result["search_queries"]),

            2

        )


if __name__ == "__main__":

    unittest.main()
