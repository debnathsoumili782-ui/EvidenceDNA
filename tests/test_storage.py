
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core import database
from core.pdf_report import generate_pdf_report


class TestDatabase(unittest.TestCase):

    def test_save_retrieve_and_delete(self):

        with TemporaryDirectory() as folder:

            directory = Path(folder)

            temporary_db = directory / "test.db"

            with patch.multiple(

                database,

                DATA_DIR=directory,

                DB_PATH=temporary_db

            ):

                database.initialize_database()

                database.initialize_report_storage()


                investigation_id = (

                    database.save_investigation(

                        "The Sun is a star.",

                        "a" * 64,

                        5,

                        18,

                        "Awaiting source investigation"

                    )

                )


                report = {

                    "investigation_id": investigation_id,

                    "claim": "The Sun is a star.",

                    "status": "Supported"

                }


                database.save_evidence_report(

                    investigation_id,

                    report

                )


                saved = database.get_evidence_report(

                    investigation_id

                )

                self.assertEqual(

                    saved["status"], "Supported"

                )


                records = database.get_investigations()

                self.assertEqual(

                    records[0]["report_available"], 1

                )


                self.assertTrue(

                    database.delete_investigation(

                        investigation_id

                    )

                )


                self.assertIsNone(

                    database.get_evidence_report(

                        investigation_id

                    )

                )

                self.assertEqual(

                    database.get_investigations(),

                    []

                )


class TestPDFReport(unittest.TestCase):

    def test_pdf_generation(self):

        report = {

            "investigation_id": 1,

            "claim": "The Sun is a star.",

            "claim_id": "a" * 64,

            "status": "Supported",

            "sources": []

        }

        result = generate_pdf_report(report)

        self.assertTrue(

            result.getvalue().startswith(b"%PDF-")

        )


if __name__ == "__main__":

    unittest.main()
