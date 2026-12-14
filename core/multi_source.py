
import json

from core.source_discovery import discover_sources
from core.web_search import search_web

from urllib.parse import urlsplit


# NORMALIZE SOURCE URL

def normalize_url(url):

    parsed = urlsplit(url)

    return (
        parsed.netloc.lower()
        + parsed.path.rstrip("/")
        + ("?" + parsed.query if parsed.query else "")
    )


# MULTI-SOURCE DISCOVERY ENGINE

def collect_sources(claim):

    all_sources = []

    errors = []


    # TAVILY WEB SEARCH

    try:

        web_sources = search_web(claim, limit=8)

        all_sources.extend(web_sources)

    except Exception:

        errors.append("Tavily search unavailable.")


    # WIKIPEDIA SEARCH

    try:

        wiki_sources = discover_sources(claim, limit=3)

        for source in wiki_sources:

            source["search_engine"] = "Wikipedia"

        all_sources.extend(wiki_sources)

    except Exception:

        errors.append("Wikipedia search unavailable.")


    # REMOVE DUPLICATE URLS

    unique_sources = []

    seen_urls = set()

    for source in all_sources:

        url = normalize_url(source["url"])

        if url in seen_urls:

            continue

        seen_urls.add(url)

        source["source_id"] = len(unique_sources) + 1

        unique_sources.append(source)


    # RETURN COMBINED RESULTS

    return {

        "sources": unique_sources,

        "total_sources": len(unique_sources),

        "errors": errors

    }


# ENGINE TEST

if __name__ == "__main__":

    claim = input("Enter claim: ").strip()

    result = collect_sources(claim)

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))

# =====================================
# BILINGUAL SOURCE DISCOVERY
# =====================================

def collect_bilingual_sources(
    original_claim,
    english_claim
):

    original_claim = original_claim.strip()

    english_claim = english_claim.strip()


    # SINGLE LANGUAGE SEARCH

    if original_claim.casefold() == english_claim.casefold():

        result = collect_sources(original_claim)

        result["search_queries"] = [original_claim]

        return result


    # ENGLISH SOURCE DISCOVERY

    english_result = collect_sources(
        english_claim
    )


    # ORIGINAL LANGUAGE SOURCE DISCOVERY

    original_result = collect_sources(
        original_claim
    )


    english_sources = english_result.get(
        "sources", []
    )

    original_sources = original_result.get(
        "sources", []
    )


    merged = []

    seen_urls = set()

    MAX_SOURCES = 11


    # MERGE AND DEDUPLICATE

    def add_sources(sources, query, limit):

        added = 0

        for source in sources:

            if (
                len(merged) >= MAX_SOURCES
                or added >= limit
            ):
                break

            url = source.get("url", "")

            if not url:
                continue

            normalized = normalize_url(url)

            if normalized in seen_urls:
                continue

            seen_urls.add(normalized)

            entry = source.copy()

            entry["source_id"] = len(merged) + 1

            entry["discovery_query"] = query

            merged.append(entry)

            added += 1


    # INITIAL ENGLISH SOURCE ALLOCATION

    add_sources(
        english_sources,
        english_claim,
        7
    )


    # ORIGINAL LANGUAGE SOURCES

    add_sources(
        original_sources,
        original_claim,
        4
    )


    # FILL REMAINING SOURCE SLOTS

    add_sources(
        english_sources,
        english_claim,
        MAX_SOURCES
    )

    add_sources(
        original_sources,
        original_claim,
        MAX_SOURCES
    )


    # COLLECT DISCOVERY WARNINGS

    errors = [

        *english_result.get("errors", []),

        *original_result.get("errors", [])

    ]


    return {

        "sources": merged,

        "total_sources": len(merged),

        "errors": errors,

        "search_queries": [

            english_claim,

            original_claim

        ]

    }
