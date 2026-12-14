
from urllib.parse import urlsplit
from core.source_independence import analyze_independence
from core.article_extraction import quote_in_evidence
from core.evidence_validation import validate_evidence

# =====================================
# EVIDENCEDNA CREDIBILITY ENGINE
# =====================================


SOURCE_REGISTRY = {

    # OFFICIAL INSTITUTIONS

    "nasa.gov": ("Official Institution", 0.85),
    "isro.gov.in": ("Official Institution", 0.85),
    "esa.int": ("Scientific Institution", 0.85),
    "who.int": ("Official Institution", 0.85),
    "un.org": ("Official Institution", 0.85),
    "nobelprize.org": ("Official Institution", 0.85),
    "royalsociety.org": ("Scientific Institution", 0.85),


    # GOVERNMENT AND LEGAL SOURCES

    "india.gov.in": ("Government Portal", 0.85),
    "pib.gov.in": ("Government Portal", 0.85),
    "legislation.gov.uk": ("Legal Repository", 0.85),
    "gov.uk": ("Government Portal", 0.85),
    "loc.gov": ("Government Archive", 0.85),
    "archives.gov": ("Government Archive", 0.85),


    # SCIENTIFIC AND ACADEMIC INSTITUTIONS

    "science.org": ("Scientific Publisher", 0.75),
    "nature.com": ("Scientific Publisher", 0.75),
    "si.edu": ("Research Institution", 0.75),
    "harvard.edu": ("Academic Institution", 0.75),
    "mit.edu": ("Academic Institution", 0.75),
    "stanford.edu": ("Academic Institution", 0.75),
    "caltech.edu": ("Academic Institution", 0.75),
    "ox.ac.uk": ("Academic Institution", 0.75),
    "cam.ac.uk": ("Academic Institution", 0.75),
    "nam.ac.uk": ("Museum", 0.75),
    "ebsco.com": ("Academic Publisher", 0.70),


    # ESTABLISHED NEWS MEDIA

    "bbc.com": ("News Media", 0.70),
    "bbc.co.uk": ("News Media", 0.70),
    "reuters.com": ("News Media", 0.70),
    "apnews.com": ("News Media", 0.70),
    "thehindu.com": ("News Media", 0.70),
    "indianexpress.com": ("News Media", 0.70),


    # SCIENCE AND EDUCATIONAL MEDIA

    "nationalgeographic.com": ("Science Media", 0.70),
    "scientificamerican.com": ("Science Media", 0.70),
    "space.com": ("Science Media", 0.65),
    "history.com": ("Educational Media", 0.60),


    # ENCYCLOPEDIAS

    "britannica.com": ("Encyclopedia", 0.65),
    "wikipedia.org": ("Open Encyclopedia", 0.55),


    # SOCIAL MEDIA AND COMMUNITY PLATFORMS

    "quora.com": ("Community Platform", 0.20),
    "reddit.com": ("Community Platform", 0.20),
    "facebook.com": ("Social Media", 0.20),
    "instagram.com": ("Social Media", 0.20),
    "fandom.com": ("Community Wiki", 0.20),
    "x.com": ("Social Media", 0.20),
    "twitter.com": ("Social Media", 0.20),
    "youtube.com": ("User-Generated Content", 0.20),
    "tiktok.com": ("Social Media", 0.20)

}



# =====================================
# PUBLISHER ALIASES
# =====================================

PUBLISHER_ALIASES = {

    "bbc.co.uk": "bbc.com",
    "twitter.com": "x.com"

}


# =====================================
# EXTRACT DOMAIN
# =====================================

def extract_domain(url):

    if not isinstance(url, str):
        return ""

    try:

        parsed = urlsplit(url.strip())

        if parsed.scheme.lower() not in {
            "http", "https"
        }:
            return ""

        if parsed.username or parsed.password:
            return ""

        domain = (
            parsed.hostname or ""
        ).lower().rstrip(".")

        return domain

    except (ValueError, TypeError):
        return ""


# =====================================
# NORMALIZE PUBLISHER
# =====================================

def normalize_publisher(domain):

    domain = domain.lower().rstrip(".")

    if domain.startswith("www."):
        domain = domain[4:]

    return PUBLISHER_ALIASES.get(
        domain,
        domain
    )


# =====================================
# SOURCE CLASSIFICATION
# =====================================

def evaluate_source(source):

    domain = extract_domain(
        source.get("url", "")
    )

    if not domain:

        return {

            "source_id": source["source_id"],

            "domain": "",

            "publisher": "unknown",

            "category": "Invalid Source",

            "weight": 0.0

        }


    # Most specific registered domain first

    registered_domains = sorted(

        SOURCE_REGISTRY,

        key=len,

        reverse=True

    )

    for registered_domain in registered_domains:

        if (

            domain == registered_domain

            or domain.endswith(
                "." + registered_domain
            )

        ):

            profile = SOURCE_REGISTRY[
                registered_domain
            ]

            publisher = normalize_publisher(
                registered_domain
            )

            return {

                "source_id": source["source_id"],

                "domain": domain,

                "publisher": publisher,

                "category": profile[0],

                "weight": profile[1]

            }


    return {

        "source_id": source["source_id"],

        "domain": domain,

        "publisher": normalize_publisher(domain),

        "category": "Unclassified Website",

        "weight": 0.35

    }


# =====================================
# MINIMUM EVIDENCE REQUIREMENTS
# =====================================

def sufficient_evidence(groups):

    strong_source = any(

        weight >= 0.80

        for weight in groups.values()

    )

    medium_sources = sum(

        weight >= 0.55

        for weight in groups.values()

    )

    return strong_source or medium_sources >= 2


# =====================================
# WEIGHTED EVIDENCE ENGINE
# =====================================

def calculate_weighted_verdict(
    sources,
    assessments
):

    source_map = {

        source["source_id"]: source

        for source in sources

    }

    profiles = {

        source["source_id"]: evaluate_source(source)

        for source in sources

    }


    # SOURCE INDEPENDENCE ANALYSIS

    independence = analyze_independence(

        sources,

        profiles

    )

    group_map = independence["source_to_group"]

    supporting = {}

    contradicting = {}

    supporting_group_publishers = {}

    contradicting_group_publishers = {}

    credibility_results = []


    # PROCESS SOURCE ASSESSMENTS

    for assessment in assessments:

        source_id = assessment.get("source_id")

        source = source_map.get(source_id)

        if source is None:
            continue

        profile = profiles[source_id].copy()

        classification = assessment.get(
            "classification", "Neutral"
        )

        group_id = group_map.get(source_id)

        profile["classification"] = classification

        profile["evidence_group"] = group_id

        credibility_results.append(profile)

        weight = profile["weight"]

        publisher = profile["publisher"]

        quote = assessment.get(
            "evidence_quote", ""
        )


        # INVALID SOURCE PROTECTION

        if weight <= 0 or group_id is None:
            continue


        # EXACT QUOTATION VALIDATION

        if not isinstance(quote, str):
            continue

        if not quote.strip():
            continue

        if not quote_in_evidence(source, quote):
            continue


        # PROGRAMMATIC EVIDENCE VALIDATION

        validation = validate_evidence(

            classification,

            quote

        )

        if validation["rejected"]:
            continue


        # GROUP-BASED SUPPORTING EVIDENCE

        if classification == "Supporting":

            supporting[group_id] = max(

                supporting.get(group_id, 0),

                weight

            )

            supporting_group_publishers.setdefault(

                group_id,

                set()

            ).add(publisher)


        # GROUP-BASED CONTRADICTING EVIDENCE

        elif classification == "Contradicting":

            contradicting[group_id] = max(

                contradicting.get(group_id, 0),

                weight

            )

            contradicting_group_publishers.setdefault(

                group_id,

                set()

            ).add(publisher)


    # DETECT CONFLICTING EVIDENCE

    conflicting_evidence = bool(

        supporting and contradicting

    )

    disputed_groups = sorted(

        set(supporting) & set(contradicting)

    )


    # EXCLUDE INTERNALLY CONFLICTING GROUPS

    for group_id in disputed_groups:

        supporting.pop(group_id, None)

        contradicting.pop(group_id, None)

        supporting_group_publishers.pop(
            group_id, None
        )

        contradicting_group_publishers.pop(
            group_id, None
        )


    # COUNT ACCEPTED PUBLISHERS

    supporting_publishers = set()

    contradicting_publishers = set()

    for publishers in (
        supporting_group_publishers.values()
    ):

        supporting_publishers.update(
            publishers
        )

    for publishers in (
        contradicting_group_publishers.values()
    ):

        contradicting_publishers.update(
            publishers
        )


    # CHECK EVIDENCE SUFFICIENCY

    has_support = sufficient_evidence(
        supporting
    )

    has_contradiction = sufficient_evidence(
        contradicting
    )


    # FINAL VERDICT

    if has_support and has_contradiction:

        verdict = "Mixed Evidence"

    elif has_support:

        verdict = "Supported"

    elif has_contradiction:

        verdict = "Contradicted"

    else:

        verdict = "Insufficient Evidence"


    # WEIGHTED SCORES

    support_score = sum(
        supporting.values()
    )

    contradiction_score = sum(
        contradicting.values()
    )


    # GROUP STATISTICS

    independence["supporting_groups"] = len(
        supporting
    )

    independence["contradicting_groups"] = len(
        contradicting
    )

    independence["disputed_groups"] = disputed_groups


    # FINAL WEIGHTED REPORT

    return {

        "verdict": verdict,

        "support_score": round(
            support_score, 2
        ),

        "contradiction_score": round(
            contradiction_score, 2
        ),

        "supporting_publishers": len(
            supporting_publishers
        ),

        "contradicting_publishers": len(
            contradicting_publishers
        ),

        "conflicting_evidence": conflicting_evidence,

        "source_credibility": credibility_results,

        "source_independence": independence

    }
