
import hashlib

from datetime import datetime, timezone

from core.database import get_evidence_report


# =====================================
# CONSOLIDATED PARAGRAPH REPORT ENGINE
# =====================================

MAX_CLAIMS = 5

MAX_PARAGRAPH_LENGTH = 5000


VALID_VERDICTS = {

    "Supported": "supported",

    "Contradicted": "contradicted",

    "Mixed Evidence": "mixed_evidence",

    "Insufficient Evidence": "insufficient_evidence"

}


def build_paragraph_report(
    paragraph,
    language,
    claim_items,
    has_more=False,
    rejected_claims=0
):

    # =====================================
    # VALIDATE PARAGRAPH
    # =====================================

    if not isinstance(paragraph, str):

        raise ValueError("Invalid paragraph.")

    paragraph = paragraph.strip()

    if not paragraph:

        raise ValueError("Paragraph cannot be empty.")

    if len(paragraph) > MAX_PARAGRAPH_LENGTH:

        raise ValueError("Paragraph is too long.")


    if language not in (
        "Bengali",
        "English",
        "Mixed",
        "Other",
        "Unknown"
    ):

        raise ValueError("Invalid language.")


    if not isinstance(claim_items, list):

        raise ValueError("Invalid claims list.")


    if not 1 <= len(claim_items) <= MAX_CLAIMS:

        raise ValueError(
            "A report must contain between 1 and 5 claims."
        )


    if not isinstance(has_more, bool):

        raise ValueError("Invalid extraction status.")


    if (
        type(rejected_claims) is not int
        or rejected_claims < 0
    ):

        raise ValueError("Invalid rejected claim count.")


    # =====================================
    # REPORT SUMMARY
    # =====================================

    summary = {

        "total_claims": len(claim_items),

        "supported": 0,

        "contradicted": 0,

        "mixed_evidence": 0,

        "insufficient_evidence": 0,

        "total_source_references": 0,

        "corrections_available": 0

    }


    consolidated_claims = []

    unique_sources = set()

    seen_investigations = set()


    # =====================================
    # RETRIEVE SAVED INVESTIGATIONS
    # =====================================

    for position, item in enumerate(
        claim_items,
        start=1
    ):

        if not isinstance(item, dict):

            raise ValueError("Invalid claim item.")


        investigation_id = item.get(
            "investigation_id"
        )

        original_claim = item.get(
            "original_claim"
        )

        source_excerpt = item.get(
            "source_excerpt"
        )


        if (
            type(investigation_id) is not int
            or investigation_id <= 0
        ):

            raise ValueError(
                "Invalid investigation ID."
            )


        if investigation_id in seen_investigations:

            raise ValueError(
                "Duplicate investigation ID."
            )

        seen_investigations.add(
            investigation_id
        )


        if not isinstance(original_claim, str):

            raise ValueError("Invalid original claim.")


        if (
            not isinstance(source_excerpt, str)
            or not source_excerpt.strip()
            or source_excerpt not in paragraph
        ):

            raise ValueError(
                "Claim excerpt does not match the paragraph."
            )


        saved_report = get_evidence_report(
            investigation_id
        )


        if saved_report is None:

            raise ValueError(
                f"Investigation {investigation_id} not found."
            )


        if saved_report.get("claim") != original_claim.strip():

            raise ValueError(
                "Claim does not match the saved investigation."
            )


        status = saved_report.get("status")


        if status not in VALID_VERDICTS:

            raise ValueError(
                "Investigation verification is incomplete."
            )


        verification = saved_report.get(
            "verification"
        ) or {}


        if verification.get("verdict") != status:

            raise ValueError(
                "Investigation verdict is inconsistent."
            )


        summary[VALID_VERDICTS[status]] += 1


        # =====================================
        # COLLECT SOURCE EVIDENCE
        # =====================================

        assessments = {

            entry["source_id"]: entry

            for entry in verification.get(
                "source_analysis", []
            )

        }


        weighted = verification.get(
            "weighted_analysis"
        ) or {}


        credibility = {

            entry["source_id"]: entry

            for entry in weighted.get(
                "source_credibility", []
            )

        }


        source_references = []


        for source in saved_report.get(
            "sources", []
        ):

            source_id = source.get("source_id")

            assessment = assessments.get(
                source_id, {}
            )

            profile = credibility.get(
                source_id, {}
            )

            url = source.get("url", "")


            if url:

                unique_sources.add(url)


            source_references.append({

                "source_id": source_id,

                "title": source.get(
                    "title", "Unknown"
                ),

                "url": url,

                "publisher": profile.get(
                    "publisher",
                    source.get("provider", "Unknown")
                ),

                "classification": assessment.get(
                    "classification", "Unassessed"
                ),

                "reason": assessment.get(
                    "reason", ""
                ),

                "evidence_quote": assessment.get(
                    "evidence_quote", ""
                ),

                "credibility_weight": profile.get(
                    "weight", 0
                ),

                "category": profile.get(
                    "category", "Unknown"
                )

            })


        summary["total_source_references"] += (
            len(source_references)
        )


        # =====================================
        # COLLECT EVIDENCE-BACKED CORRECTIONS
        # =====================================

        correction = saved_report.get(
            "correction"
        )


        if correction:

            summary["corrections_available"] += 1


        # =====================================
        # PREPARE INDIVIDUAL CLAIM SNAPSHOT
        # =====================================

        consolidated_claims.append({

            "claim_number": position,

            "investigation_id": investigation_id,

            "report_id": (
                f"ED-{investigation_id:03d}"
            ),

            "original_claim": saved_report["claim"],

            "english_claim": saved_report.get(
                "search_claim",
                saved_report["claim"]
            ),

            "source_excerpt": source_excerpt,

            "claim_fingerprint": saved_report.get(
                "claim_id"
            ),

            "status": status,

            "total_sources": len(source_references),

            "supporting_sources": verification.get(
                "supporting_sources", 0
            ),

            "contradicting_sources": verification.get(
                "contradicting_sources", 0
            ),

            "correction": correction,

            "sources": source_references

        })


    # =====================================
    # FINAL SUMMARY
    # =====================================

    summary["unique_source_urls"] = len(
        unique_sources
    )


    paragraph_hash = hashlib.sha256(
        paragraph.encode("utf-8")
    ).hexdigest()


    # =====================================
    # COMPLETE CONSOLIDATED REPORT
    # =====================================

    return {

        "report_type": "Consolidated Paragraph Report",

        "original_paragraph": paragraph,

        "paragraph_hash": paragraph_hash,

        "language": language,

        "total_claims": len(consolidated_claims),

        "has_more": has_more,

        "rejected_claims": rejected_claims,

        "summary": summary,

        "claims": consolidated_claims,

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "methodology": (

            "Consolidated report assembled from "
            "previously saved individual investigations."

        ),

        "limitations": [

            "AI classifications are heuristic assessments.",

            "Claim extraction may omit or misinterpret information.",

            "Excerpt matching does not establish semantic equivalence.",

            "Unique source URLs do not prove source independence.",

            "Suggested corrections are not independently verified.",

            "The report covers submitted investigations, "
            "not necessarily every claim in the paragraph."

        ]

    }
