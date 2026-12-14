
import json
import re
import time

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError


BASE_DIR = Path(__file__).resolve().parent

API_URL = "http://127.0.0.1:5000/api/analyze"


# READ EXISTING API ACTION HEADER

script = (
    BASE_DIR / "static" / "script.js"
).read_text(encoding="utf-8")

header_match = re.search(
    r"""["']([^"']+)["']\s*:\s*["']analyze-claim["']""",
    script
)

if not header_match:
    raise RuntimeError(
        "API action header not found in script.js"
    )

ACTION_HEADER = header_match.group(1)


# BENCHMARK DATASET

TEST_CASES = [

    (
        "The Sun is a star.",
        ("Supported",)
    ),

    (
        "The Earth has two natural moons.",
        ("Contradicted",)
    ),

    (
        "India gained independence in 1947.",
        ("Supported",)
    ),

    (
        "Rabindranath Tagore received the Nobel Prize in Literature in 1915.",
        ("Contradicted",)
    ),

    (
        "চন্দ্রযান-৩ ২০২৩ সালে চাঁদে অবতরণ করে।",
        ("Supported",)
    ),

    (
        "ভারত ১৯৫০ সালে স্বাধীনতা লাভ করে।",
        ("Contradicted",)
    ),

    (
        "রবীন্দ্রনাথ ঠাকুর ১৯১৩ সালে সাহিত্যে নোবেল পুরস্কার লাভ করেন।",
        ("Supported",)
    ),

    (
        "A secret organization built a permanent human settlement on Neptune in 1995.",
        ("Insufficient Evidence", "Contradicted")
    )

]


def run_benchmark():

    passed = 0
    failed = 0
    errors = 0
    completed = 0

    start_time = time.perf_counter()

    print("\n" + "=" * 60)
    print("EVIDENCEDNA - LIVE ACCURACY BENCHMARK")
    print("=" * 60)

    for index, (claim, expected) in enumerate(
        TEST_CASES,
        start=1
    ):

        print(f"\nTEST {index:02d}")
        print("Claim:", claim)
        print("Expected:", " or ".join(expected))
        print("Analyzing...", flush=True)

        try:

            request = Request(
                API_URL,
                data=json.dumps({
                    "claim": claim
                }).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    ACTION_HEADER: "analyze-claim"
                },
                method="POST"
            )

            with urlopen(
                request,
                timeout=300
            ) as response:

                data = json.load(response)

            verification = (
                data.get("verification") or {}
            )

            verdict = verification.get(
                "verdict",
                data.get("status", "Unavailable")
            )

            print("Actual:", verdict)

            print(
                "Investigation ID:",
                data.get("investigation_id")
            )

            print(
                "Sources:",
                data.get("total_sources", 0)
            )

            print(
                "Supporting:",
                verification.get("supporting_sources", 0)
            )

            print(
                "Contradicting:",
                verification.get("contradicting_sources", 0)
            )

            if not verification.get("verdict"):

                errors += 1

                print(
                    "Verification error:",
                    data.get("verification_error")
                )

                print("Stopping to avoid wasting API credits.")
                break

            completed += 1

            if verdict in expected:

                passed += 1
                print("RESULT: PASS")

            else:

                failed += 1
                print("RESULT: FAIL")

        except HTTPError as error:

            errors += 1

            print("HTTP ERROR:", error.code)
            print(error.read().decode(
                "utf-8",
                errors="replace"
            ))

            break

        except Exception as error:

            errors += 1
            print("ERROR:", error)
            break

        print("-" * 60)

    elapsed = time.perf_counter() - start_time

    print("\n" + "=" * 60)
    print("FINAL BENCHMARK SUMMARY")
    print("=" * 60)

    print("Total test cases:", len(TEST_CASES))
    print("Completed:", completed)
    print("Passed:", passed)
    print("Failed:", failed)
    print("Errors:", errors)

    print(
        "Benchmark pass rate:",
        f"{passed / len(TEST_CASES) * 100:.2f}%"
    )

    print(
        "Execution time:",
        f"{elapsed:.2f} seconds"
    )

    print("=" * 60)


if __name__ == "__main__":
    run_benchmark()
