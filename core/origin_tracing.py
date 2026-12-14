
from datetime import date, datetime, timezone

from email.utils import parsedate_to_datetime

from core.article_extraction import quote_in_evidence
from urllib.parse import urlsplit

# =====================================
# INFORMATION ORIGIN TRACING ENGINE
# =====================================


# NORMALIZE PUBLICATION DATE

def parse_publication_date(value):

    if value is None:

        return None, "Unknown"

    if not isinstance(value, str):

        return None, "Invalid"

    value = value.strip()

    if not value:

        return None, "Unknown"


    # ISO DATE FORMAT

    try:

        parsed = date.fromisoformat(value)

    except ValueError:

        # ISO DATETIME FORMAT

        try:

            parsed = datetime.fromisoformat(
                value.replace("Z", "+00:00")
            ).date()

        except ValueError:

            # RFC PUBLICATION DATE FORMAT

            try:

                parsed = parsedate_to_datetime(
                    value
                ).date()

            except (
                ValueError,
                TypeError,
                OverflowError,
                AttributeError
            ):

                return None, "Invalid"


    # REJECT FUTURE PUBLICATION DATES

    today = datetime.now(timezone.utc).date()

    if parsed > today:

        return None, "Invalid"


    return parsed, "Available"


# FIND EARLIEST SOURCE CANDIDATES

def find_earliest_sources(timeline):

    if not timeline:

        return None

    earliest_date = timeline[0]["publication_date"]

    candidates = [

        entry

        for entry in timeline

        if entry["publication_date"] == earliest_date

    ]

    return {

        "publication_date": earliest_date,

        "candidate_count": len(candidates),

        "sources": candidates

    }


# TRACE INFORMATION ORIGIN

def trace_information_origin(sources, verification):

    verification = verification or {}

    assessments = {

        item["source_id"]: item

        for item in verification.get(
            "source_analysis", []
        )

    }


    weighted = verification.get(
        "weighted_analysis"
    ) or {}


    profiles = {

        item["source_id"]: item

        for item in weighted.get(
            "source_credibility", []
        )

    }


    timeline = []

    unknown_dates = []

    invalid_dates = []


    # PROCESS ALL RETRIEVED SOURCES

    for source in sources:

        source_id = source["source_id"]

        assessment = assessments.get(
            source_id, {}
        )

        profile = profiles.get(
            source_id, {}
        )

        classification = assessment.get(
            "classification", "Unassessed"
        )


        # REQUIRE VALIDATED EVIDENCE

        if classification in (
            "Supporting",
            "Contradicting"
        ):

            if not quote_in_evidence(
                source,
                assessment.get("evidence_quote", "")
            ):

                classification = "Unassessed"



        # VALIDATE PUBLICATION DATE METADATA

        raw_date = source.get("published_date")

        try:

            domain = (
                urlsplit(source.get("url", "")).hostname
                or ""
            ).lower().rstrip(".")

        except (ValueError, TypeError):

            domain = ""

        provider = str(
            source.get("provider", "")
        ).strip().lower()

        is_wikipedia = (
            domain == "wikipedia.org"
            or domain.endswith(".wikipedia.org")
            or provider == "wikipedia"
        )

        date_metadata_type = source.get(
            "date_metadata_type", ""
        )

        if (
            is_wikipedia
            or date_metadata_type in {
                "Last Modified",
                "Creation Date"
            }
        ):

            published = None

            date_status = "Unknown"

        else:

            published, date_status = (
                parse_publication_date(raw_date)
            )



        entry = {

            "source_id": source_id,

            "title": source.get("title", ""),

            "url": source.get("url", ""),

            "publisher": profile.get(
                "publisher",
                source.get("provider", "Unknown")
            ),

            "classification": classification,

            "evidence_group": profile.get(
                "evidence_group"
            ),

            "publication_date":
                published.isoformat()
                if published else None,

            "reported_date": raw_date,

            "date_status": date_status,

            "days_since_earliest": None,

            "days_since_previous": None

        }


        if date_status == "Unknown":

            unknown_dates.append(entry)

        elif date_status == "Invalid":

            invalid_dates.append(entry)

        else:

            timeline.append(entry)


    # CHRONOLOGICAL SORTING

    timeline.sort(

        key=lambda item: (

            item["publication_date"],

            item["source_id"]

        )

    )


    # CALCULATE PUBLICATION GAPS

    if timeline:

        first_date = date.fromisoformat(
            timeline[0]["publication_date"]
        )

        previous_date = first_date


        for entry in timeline:

            current_date = date.fromisoformat(
                entry["publication_date"]
            )

            entry["days_since_earliest"] = (
                current_date - first_date
            ).days

            entry["days_since_previous"] = (
                current_date - previous_date
            ).days

            previous_date = current_date


    # FILTER SUPPORTING EVIDENCE

    supporting = [

        entry

        for entry in timeline

        if entry["classification"] == "Supporting"

    ]


    # FILTER CONTRADICTING EVIDENCE

    contradicting = [

        entry

        for entry in timeline

        if entry["classification"] == "Contradicting"

    ]


    # BUILD ORIGIN REPORT

    return {

        "total_sources": len(sources),

        "dated_sources": len(timeline),

        "unknown_date_count": len(unknown_dates),

        "invalid_date_count": len(invalid_dates),

        "dated_supporting_sources": len(supporting),

        "dated_contradicting_sources":
            len(contradicting),

        "earliest_retrieved_source":
            find_earliest_sources(timeline),

        "earliest_supporting_source":
            find_earliest_sources(supporting),

        "earliest_contradicting_source":
            find_earliest_sources(contradicting),

        "publication_timeline": timeline,

        "unknown_dates": unknown_dates,

        "invalid_dates": invalid_dates,

        "origin_confirmed": False,

        "analysis_method":
            "Retrieved publication metadata; "
            "editable Wikipedia pages excluded from dated tracing. "
            "Publication dates do not establish information origin.",

        "date_precision": "Day",

        "analyzed_at":
            datetime.now(timezone.utc).isoformat()

    }
