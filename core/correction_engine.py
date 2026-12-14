
from core.article_extraction import quote_in_evidence


# =====================================
# EVIDENCE-BACKED CORRECTION ENGINE
# =====================================

def build_correction(sources, verification):

    if not verification:
        return None

    if verification.get("verdict") != "Contradicted":
        return None

    source_map = {
        source["source_id"]: source
        for source in sources
    }

    weighted = verification.get(
        "weighted_analysis"
    ) or {}

    credibility_map = {
        item["source_id"]: item
        for item in weighted.get(
            "source_credibility", []
        )
    }

    candidates = []

    for assessment in verification.get(
        "source_analysis", []
    ):

        if assessment.get(
            "classification"
        ) != "Contradicting":
            continue

        source_id = assessment.get("source_id")

        source = source_map.get(source_id)

        quote = assessment.get("evidence_quote")

        if not source:
            continue

        if not isinstance(quote, str):
            continue

        if not quote.strip():
            continue

        if not quote_in_evidence(source, quote):
            continue

        profile = credibility_map.get(
            source_id, {}
        )

        candidates.append({

            "source_id": source_id,

            "suggested_correction":
                assessment.get("reason", ""),

            "evidence_quote": quote,

            "source_title":
                source.get("title", "Unknown"),

            "source_url":
                source.get("url", ""),

            "publisher":
                profile.get(
                    "publisher",
                    source.get("provider", "Unknown")
                ),

            "category":
                profile.get(
                    "category", "Unknown"
                ),

            "credibility_weight":
                profile.get("weight", 0),

            "quotation_verified": True,

            "correction_independently_verified": False

        })

    if not candidates:
        return None

    candidates.sort(
        key=lambda item: (
            -item["credibility_weight"],
            item["source_id"]
        )
    )

    return {

        "status": "Suggested Correction",

        "primary_correction": candidates[0],

        "alternative_evidence": candidates[1:],

        "total_evidence_sources": len(candidates),

        "method": (
            "AI explanation based on validated "
            "contradicting evidence quotations."
        )

    }
