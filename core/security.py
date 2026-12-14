
import os
import hmac
import math

from collections import deque
from threading import Lock
from time import monotonic

from flask import request, jsonify


# =====================================
# EVIDENCEDNA SECURITY ENGINE
# =====================================

MAX_REQUESTS_PER_MINUTE = 5

RATE_LIMIT_WINDOW = 60


def configure_security(app):

    public_mode = (
        os.getenv(
            "EVIDENCEDNA_PUBLIC_MODE", "0"
        ) == "1"
    )

    access_password = os.getenv(
        "EVIDENCEDNA_ACCESS_PASSWORD", ""
    )

    if public_mode and not access_password:

        raise RuntimeError(
            "Public mode requires an access password."
        )


    request_times = deque()

    rate_lock = Lock()


    # AUTHENTICATION AND REQUEST PROTECTION

    @app.before_request
    def protect_application():

        # PASSWORD PROTECTION FOR PUBLIC MODE

        if public_mode:

            auth = request.authorization

            authorized = False

            if auth and auth.type.lower() == "basic":

                username_valid = hmac.compare_digest(

                    (auth.username or "").encode("utf-8"),

                    b"evidencedna"

                )

                password_valid = hmac.compare_digest(

                    (auth.password or "").encode("utf-8"),

                    access_password.encode("utf-8")

                )

                authorized = (
                    username_valid and password_valid
                )


            if not authorized:

                response = jsonify({

                    "error": "Authentication required."

                })

                response.status_code = 401

                response.headers[
                    "WWW-Authenticate"
                ] = 'Basic realm="EvidenceDNA", charset="UTF-8"'

                return response


        # PROTECT ANALYSIS REQUESTS

        if (

            request.path in ("/api/analyze", "/api/extract-claims")

            and request.method == "POST"

        ):

            if not request.is_json:

                return jsonify({

                    "error": "JSON request required."

                }), 415

            expected_action = (
                "extract-claims"
                if request.path == "/api/extract-claims"
                else "analyze-claim"
            )

            if request.headers.get(
                    "X-EvidenceDNA-Action"
            ) != expected_action:

                return jsonify({

                    "error": "Invalid analysis request."

                }), 403


            # RATE LIMIT PUBLIC API USAGE

            if public_mode:

                with rate_lock:

                    now = monotonic()

                    while (

                        request_times

                        and now - request_times[0]
                        >= RATE_LIMIT_WINDOW

                    ):

                        request_times.popleft()


                    if len(request_times) >= MAX_REQUESTS_PER_MINUTE:

                        retry_after = max(

                            1,

                            math.ceil(

                                RATE_LIMIT_WINDOW
                                - (now - request_times[0])

                            )

                        )

                        response = jsonify({

                            "error":
                                "Too many analysis requests. "
                                "Please try again later."

                        })

                        response.status_code = 429

                        response.headers[
                            "Retry-After"
                        ] = str(retry_after)

                        return response


                    request_times.append(now)


    # SECURITY RESPONSE HEADERS

    @app.after_request
    def add_security_headers(response):

        response.headers[
            "X-Content-Type-Options"
        ] = "nosniff"

        response.headers[
            "X-Frame-Options"
        ] = "DENY"

        response.headers[
            "Referrer-Policy"
        ] = "no-referrer"

        response.headers[
            "Permissions-Policy"
        ] = "camera=(), microphone=(), geolocation=()"


        if not request.path.startswith("/static/"):

            response.headers[
                "Cache-Control"
            ] = "no-store"


        return response
