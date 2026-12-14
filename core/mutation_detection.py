
import re
import unicodedata
from difflib import SequenceMatcher

from datetime import datetime, timezone

from core.article_extraction import quote_in_evidence



# =====================================
# MULTILINGUAL DATE CONFIGURATION
# =====================================

MONTH_MAP = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,

    "জানুয়ারি": 1,
    "জানুয়ারি": 1,
    "ফেব্রুয়ারি": 2,
    "ফেব্রুয়ারি": 2,
    "মার্চ": 3,
    "এপ্রিল": 4,
    "মে": 5,
    "জুন": 6,
    "জুলাই": 7,
    "আগস্ট": 8,
    "আগষ্ট": 8,
    "অগাস্ট": 8,
    "সেপ্টেম্বর": 9,
    "অক্টোবর": 10,
    "নভেম্বর": 11,
    "ডিসেম্বর": 12
}

MONTHS = "|".join(
    re.escape(month)
    for month in MONTH_MAP
)

BENGALI_DIGITS = str.maketrans(
    "০১২৩৪৫৬৭৮৯",
    "0123456789"
)

QUANTITY_PATTERN = (
    r"(?<!\w)"
    r"(\d+(?:,\d{3})*(?:\.\d+)?)"
    r"\s*"
    r"(%|percent\b|km\b|kg\b|"
    r"million\b|billion\b|"
    r"kilometers?\b|kilometres?\b|"
    r"kilograms?\b|meters?\b|metres?\b|"
    r"years?\b|days?\b|hours?\b)"
)


# =====================================
# NORMALIZE DIGITS AND EVIDENCE TEXT
# =====================================

def normalize_digits(text):

    return (text or "").translate(
        BENGALI_DIGITS
    )


def normalize_text(text):

    text = unicodedata.normalize(
        "NFC",
        normalize_digits(text).casefold()
    )

    cleaned = "".join(

        character

        if unicodedata.category(character)[0]
        in {"L", "M", "N"}

        else " "

        for character in text

    )

    return cleaned.split()


# =====================================
# WORDING SIMILARITY
# =====================================

def wording_similarity(first, second):

    return SequenceMatcher(

        None,

        normalize_text(first),

        normalize_text(second),

        autojunk=False

    ).ratio()


# =====================================
# EXTRACT DATE MENTIONS WITH POSITIONS
# =====================================

def extract_date_mentions(text):

    text = normalize_digits(text)

    mentions = []

    day_first = (
        rf"\b(\d{{1,2}})"
        rf"(?:st|nd|rd|th)?\s+"
        rf"({MONTHS})\s+(\d{{4}})\b"
    )

    month_first = (
        rf"\b({MONTHS})\s+"
        rf"(\d{{1,2}})"
        rf"(?:st|nd|rd|th)?,?\s+"
        rf"(\d{{4}})\b"
    )

    iso_format = (
        r"\b(\d{4})-(\d{2})-(\d{2})\b"
    )


    def add_date(year, month, day, match):

        try:

            normalized = datetime(

                int(year),

                int(month),

                int(day)

            ).date().isoformat()

            mentions.append({

                "date": normalized,

                "start": match.start(),

                "end": match.end()

            })

        except (ValueError, TypeError):

            pass


    for match in re.finditer(
        day_first,
        text,
        re.IGNORECASE
    ):

        day, month, year = match.groups()

        add_date(
            year,
            MONTH_MAP[month.casefold()],
            day,
            match
        )


    for match in re.finditer(
        month_first,
        text,
        re.IGNORECASE
    ):

        month, day, year = match.groups()

        add_date(
            year,
            MONTH_MAP[month.casefold()],
            day,
            match
        )


    for match in re.finditer(
        iso_format,
        text
    ):

        year, month, day = match.groups()

        add_date(
            year,
            month,
            day,
            match
        )


    return sorted(
        mentions,
        key=lambda item: item["start"]
    )


# =====================================
# EXTRACT NORMALIZED DATES
# =====================================

def extract_dates(text):

    return sorted({

        item["date"]

        for item in extract_date_mentions(text)

    })


# =====================================
# DETECT PUBLICATION DATE CONTEXT
# =====================================

def has_publication_context(text):

    text = (text or "").casefold()

    markers = (

        "published",
        "publication",
        "posted",
        "updated",
        "last modified",

        "প্রকাশিত",
        "প্রকাশের তারিখ",
        "প্রকাশনা",
        "আপডেট",
        "সর্বশেষ সংশোধন"

    )

    return any(
        marker in text
        for marker in markers
    )


# =====================================
# CONTEXT COMPARISON
# =====================================

def masked_context(text, start, end):

    masked = (

        text[:start]

        + " EVIDENCEVALUE "

        + text[end:]

    )

    return normalize_text(masked)


def same_context(
    first,
    second,
    first_span,
    second_span
):

    first_context = masked_context(

        first,

        first_span[0],

        first_span[1]

    )

    second_context = masked_context(

        second,

        second_span[0],

        second_span[1]

    )

    meaningful_words = [

        word

        for word in first_context

        if word not in {

            "evidencevalue",
            "date",
            "on",
            "in",
            "the",
            "at",
            "তারিখ",
            "সালে"

        }

        and any(
            character.isalpha()
            for character in word
        )

    ]

    return (

        bool(meaningful_words)

        and first_context == second_context

    )


# =====================================
# CONTEXT-AWARE DATE COMPARISON
# =====================================

def compare_dates(first, second):

    first_mentions = extract_date_mentions(
        first
    )

    second_mentions = extract_date_mentions(
        second
    )


    # Avoid ambiguous multiple-date quotations.

    if (
        len(first_mentions) != 1
        or len(second_mentions) != 1
    ):

        return False


    # Publication dates are not event dates.

    if (
        has_publication_context(first)
        or has_publication_context(second)
    ):

        return False


    a = first_mentions[0]

    b = second_mentions[0]


    if a["date"] == b["date"]:

        return False


    return same_context(

        first,

        second,

        (a["start"], a["end"]),

        (b["start"], b["end"])

    )


# =====================================
# EXTRACT NUMERICAL VALUES
# =====================================

def extract_quantities(text):

    text = normalize_digits(text)

    aliases = {

        "percent": "%",

        "kilometer": "km",
        "kilometers": "km",
        "kilometre": "km",
        "kilometres": "km",

        "kilogram": "kg",
        "kilograms": "kg",

        "meter": "m",
        "meters": "m",
        "metre": "m",
        "metres": "m"

    }

    quantities = {}


    for number, unit in re.findall(

        QUANTITY_PATTERN,

        text,

        flags=re.IGNORECASE

    ):

        unit = unit.casefold()

        unit = aliases.get(
            unit,
            unit
        )

        if unit in (
            "years",
            "days",
            "hours"
        ):

            unit = unit[:-1]


        value = float(
            number.replace(",", "")
        )


        quantities.setdefault(
            unit,
            set()
        ).add(value)


    return {

        unit: sorted(values)

        for unit, values in quantities.items()

    }


# =====================================
# RAW NUMERICAL DIFFERENCES
# =====================================

def compare_quantities(first, second):

    first_values = extract_quantities(first)

    second_values = extract_quantities(second)

    differences = []

    common_units = sorted(

        set(first_values)

        & set(second_values)

    )


    for unit in common_units:

        a = first_values[unit]

        b = second_values[unit]


        if set(a).isdisjoint(b):

            differences.append({

                "unit": unit,

                "reference_values": a,

                "compared_values": b

            })


    return differences


# =====================================
# CONTEXT-AWARE NUMERICAL COMPARISON
# =====================================

def compare_contextual_quantities(
    first,
    second
):

    first_matches = list(

        re.finditer(

            QUANTITY_PATTERN,

            normalize_digits(first),

            re.IGNORECASE

        )

    )

    second_matches = list(

        re.finditer(

            QUANTITY_PATTERN,

            normalize_digits(second),

            re.IGNORECASE

        )

    )


    # Avoid ambiguous multiple quantities.

    if (
        len(first_matches) != 1
        or len(second_matches) != 1
    ):

        return []


    if not same_context(

        first,

        second,

        first_matches[0].span(),

        second_matches[0].span()

    ):

        return []


    return compare_quantities(
        first,
        second
    )


# =====================================
# COMPARE TWO EVIDENCE QUOTATIONS
# =====================================

def compare_evidence(reference, compared):

    first = reference["evidence_quote"]

    second = compared["evidence_quote"]


    similarity = wording_similarity(
        first,
        second
    )


    first_dates = extract_dates(first)

    second_dates = extract_dates(second)


    # Context-aware date differences.

    date_difference = compare_dates(
        first,
        second
    )


    # Context-aware numerical differences.

    numerical_differences = (
        compare_contextual_quantities(
            first,
            second
        )
    )


    classification_conflict = (

        reference["classification"]

        != compared["classification"]

    )


    flags = []


    if date_difference:

        flags.append("Date Variation")


    if numerical_differences:

        flags.append("Numerical Variation")


    if classification_conflict:

        flags.append(
            "Classification Conflict"
        )


    if not flags:

        if first == second:

            flags.append(
                "Exact Evidence Match"
            )

        else:

            flags.append(
                "Wording Variation"
            )


    return {

        "reference_source_id":
            reference["source_id"],

        "compared_source_id":
            compared["source_id"],

        "reference_quote": first,

        "compared_quote": second,

        "reference_classification":
            reference["classification"],

        "compared_classification":
            compared["classification"],

        "wording_similarity":
            round(similarity, 4),

        "reference_dates":
            first_dates,

        "compared_dates":
            second_dates,

        "date_difference":
            date_difference,

        "numerical_differences":
            numerical_differences,

        "classification_conflict":
            classification_conflict,

        "variation_types":
            flags,

        "mutation_confirmed": False

    }


# MAIN MUTATION ANALYSIS

def detect_mutations(sources, verification):

    verification = verification or {}


    origin = verification.get(
        "origin_analysis"
    ) or {}


    date_map = {

        entry["source_id"]:
            entry["publication_date"]

        for entry in origin.get(
            "publication_timeline", []
        )

    }


    source_map = {

        source["source_id"]: source

        for source in sources

    }


    evidence = []


    # COLLECT VALIDATED RELEVANT EVIDENCE

    for assessment in verification.get(
        "source_analysis", []
    ):

        source_id = assessment["source_id"]

        source = source_map.get(source_id)


        if source is None:

            continue


        classification = assessment.get(
            "classification"
        )


        if classification not in (

            "Supporting",

            "Contradicting"

        ):

            continue


        quote = assessment.get(
            "evidence_quote", ""
        )


        if not quote_in_evidence(
            source,
            quote
        ):

            continue


        evidence.append({

            "source_id": source_id,

            "title": source.get("title", ""),

            "publisher":
                source.get("provider", "Unknown"),

            "publication_date":
                date_map.get(source_id),

            "classification": classification,

            "evidence_quote": quote

        })


    # SORT DATED EVIDENCE FIRST

    evidence.sort(

        key=lambda item: (

            item["publication_date"] is None,

            item["publication_date"] or "",

            item["source_id"]

        )

    )


    reference = evidence[0] if evidence else None

    comparisons = []


    if reference:

        for compared in evidence[1:]:

            comparison = compare_evidence(

                reference,

                compared

            )


            comparison["reference_date"] = (
                reference["publication_date"]
            )

            comparison["compared_date"] = (
                compared["publication_date"]
            )


            comparison["chronology_available"] = bool(

                reference["publication_date"]

                and compared["publication_date"]

            )


            comparisons.append(comparison)


    # SUMMARY STATISTICS

    return {

        "total_sources": len(sources),

        "eligible_evidence_sources":
            len(evidence),

        "reference_source": reference,

        "reference_basis":

            "Earliest dated eligible evidence"

            if reference and
            reference["publication_date"]

            else "Undated reference by source ID"

            if reference

            else "No eligible evidence",


        "total_comparisons":
            len(comparisons),


        "exact_matches": sum(

            "Exact Evidence Match"
            in item["variation_types"]

            for item in comparisons

        ),


        "wording_variations": sum(

            "Wording Variation"
            in item["variation_types"]

            for item in comparisons

        ),


        "date_variations": sum(

            item["date_difference"]

            for item in comparisons

        ),


        "numerical_variations": sum(

            bool(item["numerical_differences"])

            for item in comparisons

        ),


        "classification_conflicts": sum(

            item["classification_conflict"]

            for item in comparisons

        ),


        "comparisons": comparisons,

        "mutation_confirmed": False,

        "analysis_method":
            "Context-aware multilingual evidence quotation comparison",

        "analyzed_at":
            datetime.now(timezone.utc).isoformat()

    }
