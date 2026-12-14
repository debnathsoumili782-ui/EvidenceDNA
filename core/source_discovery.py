
import json
import re
import html

from urllib.request import Request, urlopen
from urllib.parse import urlencode
from core.article_extraction import build_article_fields

# SOURCE DISCOVERY CONFIGURATION

SEARCH_URL = "https://en.wikipedia.org/w/api.php"

USER_AGENT = "EvidenceDNA/0.1 (local development)"


# REMOVE HTML TAGS

def clean_text(text):

    text = re.sub(r"<[^>]+>", "", text)

    return html.unescape(text).strip()


# SEARCH SOURCES

def discover_sources(claim, limit=5):

    parameters = {

        "action": "query",

        "list": "search",

        "srsearch": claim,

        "srlimit": limit,

        "srprop": "snippet|timestamp",

        "format": "json"

    }

    url = SEARCH_URL + "?" + urlencode(parameters)

    request = Request(

        url,

        headers={

            "User-Agent": USER_AGENT,

            "Accept": "application/json"

        }

    )

    with urlopen(request, timeout=15) as response:

        data = json.load(response)

    if "error" in data:

        raise RuntimeError("Source discovery failed.")

    results = data.get("query", {}).get("search", [])

    sources = []

    for index, item in enumerate(results, start=1):

        source = {

            "source_id": index,

            "title": item["title"],

            "url": (
                "https://en.wikipedia.org/?curid="
                + str(item["pageid"])
            ),

            "description": clean_text(
                item.get("snippet", "")
            ),

            "provider": "Wikipedia",
            **build_article_fields(None),

            "published_date": None,
            "last_modified": item.get("timestamp"),
            "date_metadata_type": "Last Modified",

            "verification_status": "Unverified"

        }

        sources.append(source)

    return sources


# MODULE TEST

if __name__ == "__main__":

    claim = input("Enter claim: ")

    try:

        sources = discover_sources(claim)

        print(json.dumps(

            sources,

            indent=4,

            ensure_ascii=False

        ))

        print("\nTotal sources found:", len(sources))

    except Exception as error:

        print("Source discovery failed:", error)
