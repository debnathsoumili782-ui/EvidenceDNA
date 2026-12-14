
import os
import unittest

from unittest.mock import patch

from flask import Flask, jsonify

from core.security import configure_security


class TestSecurity(unittest.TestCase):

    def create_app(self, public_mode=False):

        app = Flask(__name__)

        app.config["TESTING"] = True

        with patch.dict(

            os.environ,

            {

                "EVIDENCEDNA_PUBLIC_MODE":
                    "1" if public_mode else "0",

                "EVIDENCEDNA_ACCESS_PASSWORD":
                    "test-password"

            }

        ):

            configure_security(app)


        @app.route("/api/analyze", methods=["POST"])
        def analyze():

            return jsonify({"success": True})


        @app.route("/history")
        def history():

            return jsonify({"success": True})


        return app.test_client()


    def test_missing_action_header(self):

        client = self.create_app()

        response = client.post(

            "/api/analyze",

            json={"claim": "Test claim"}

        )

        self.assertEqual(response.status_code, 403)


    def test_invalid_content_type(self):

        client = self.create_app()

        response = client.post(

            "/api/analyze",

            data="Invalid request"

        )

        self.assertEqual(response.status_code, 415)


    def test_valid_request(self):

        client = self.create_app()

        response = client.post(

            "/api/analyze",

            json={"claim": "Test claim"},

            headers={

                "X-EvidenceDNA-Action":
                    "analyze-claim"

            }

        )

        self.assertEqual(response.status_code, 200)


    def test_public_authentication(self):

        client = self.create_app(public_mode=True)

        response = client.get("/history")

        self.assertEqual(response.status_code, 401)


    def test_security_headers(self):

        client = self.create_app()

        response = client.get("/history")

        self.assertEqual(

            response.headers["X-Frame-Options"],

            "DENY"

        )

        self.assertEqual(

            response.headers["Cache-Control"],

            "no-store"

        )


    def test_rate_limiting(self):

        client = self.create_app(public_mode=True)

        for _ in range(5):

            response = client.post(

                "/api/analyze",

                json={"claim": "Test claim"},

                auth=(
                    "evidencedna",
                    "test-password"
                ),

                headers={

                    "X-EvidenceDNA-Action":
                        "analyze-claim"

                }

            )

            self.assertEqual(
                response.status_code, 200
            )


        response = client.post(

            "/api/analyze",

            json={"claim": "Test claim"},

            auth=(
                "evidencedna",
                "test-password"
            ),

            headers={

                "X-EvidenceDNA-Action":
                    "analyze-claim"

            }

        )

        self.assertEqual(response.status_code, 429)


if __name__ == "__main__":

    unittest.main()
