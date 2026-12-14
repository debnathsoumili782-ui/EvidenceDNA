
import re


# =====================================
# EVIDENCE ADMISSIBILITY VALIDATION
# =====================================

DECISIVE_CLASSIFICATIONS = {
    "Supporting",
    "Contradicting"
}


# =====================================
# DETECT UNANSWERED MCQ
# =====================================

def is_unanswered_mcq(text):

    if not isinstance(text, str):
        return False

    option_pattern = (
        r"(?<!\w)[A-Da-dকখগঘ][.)।:]"
        r"(?=\s|\d)"
    )

    options = re.findall(
        option_pattern,
        text
    )

    if len(options) < 2:
        return False

    has_question = (
        "?" in text
        or "？" in text
    )

    if not has_question:
        return False

    answer_pattern = (
        r"\b(?:correct answer|answer|solution)"
        r"\s*[:：]"
        r"|(?:সঠিক উত্তর|উত্তর|সমাধান)"
        r"\s*[:ঃ]"
    )

    explicit_answer = re.search(
        answer_pattern,
        text,
        re.IGNORECASE
    )

    return explicit_answer is None


# =====================================
# DETECT EMPTY EVIDENCE
# =====================================

def is_empty_evidence(text):

    if not isinstance(text, str):
        return True

    if not text.strip():
        return True

    return not any(
        character.isalnum()
        for character in text
    )


# =====================================
# MAIN VALIDATION FUNCTION
# =====================================

def validate_evidence(
    classification,
    evidence_quote
):

    if classification not in (
        DECISIVE_CLASSIFICATIONS
    ):

        return {
            "classification": classification,
            "rejected": False,
            "reason": None
        }


    if is_empty_evidence(evidence_quote):

        return {

            "classification": "Neutral",

            "rejected": True,

            "reason":
                "Evidence quotation is empty or invalid."

        }


    if is_unanswered_mcq(evidence_quote):

        return {

            "classification": "Neutral",

            "rejected": True,

            "reason":
                "Unanswered multiple-choice question "
                "does not establish factual evidence."

        }


    return {

        "classification": classification,

        "rejected": False,

        "reason": None

    }
