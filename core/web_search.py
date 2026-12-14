
import os
import json

from pathlib import Path
from dotenv import load_dotenv
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from urllib.error import HTTPError, URLError
from core.article_extraction import build_article_fields

# LOAD ENVIRONMENT VARIABLES

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

SEARCH_URL = "https://api.tavily.com/search"


# WEB SEARCH ENGINE

def search_web(claim, limit=8):

    if not TAVILY_API_KEY:

        raise RuntimeError("Tavily API key not found.")

    payload = {

        "query": claim,

        "search_depth": "basic",

        "topic": "general",

        "max_results": limit,

        "include_answer": False,

        "include_raw_content": "text",

        "include_published_date": True,

        "include_images": False,

        "auto_parameters": False,


        "include_domains": [

            # OFFICIAL SCIENTIFIC SOURCES
            "nasa.gov",
            "isro.gov.in",
            "esa.int",
            "who.int",
            "un.org",
            "nobelprize.org",
            "royalsociety.org",

            # GOVERNMENT AND LEGAL SOURCES
            "india.gov.in",
            "pib.gov.in",
            "gov.uk",
            "legislation.gov.uk",
            "loc.gov",
            "archives.gov",

            # ACADEMIC AND RESEARCH SOURCES
            "science.org",
            "nature.com",
            "si.edu",
            "harvard.edu",
            "mit.edu",
            "stanford.edu",
            "caltech.edu",
            "ox.ac.uk",
            "cam.ac.uk",
            "nam.ac.uk",
            "ebsco.com",

            # ENCYCLOPEDIAS
            "britannica.com",

            # ESTABLISHED NEWS MEDIA
            "reuters.com",
            "apnews.com",
            "bbc.com",
            "bbc.co.uk",
            "thehindu.com",
            "indianexpress.com",

            # SCIENTIFIC AND EDUCATIONAL MEDIA
            "scientificamerican.com",
            "nationalgeographic.com",
            "space.com",
            "history.com"

        ],

        "include_domains_mode": "prefer",


    }


    request = Request(

        SEARCH_URL,

        data=json.dumps(payload).encode("utf-8"),

        headers={

            "Authorization": f"Bearer {TAVILY_API_KEY}",

            "Content-Type": "application/json"

        },

        method="POST"

    )


    try:

        with urlopen(request, timeout=30) as response:

            data = json.load(response)

    except HTTPError as error:

        raise RuntimeError(
            f"Tavily API error: {error.code}"
        ) from None

    except URLError:

        raise RuntimeError(
            "Unable to connect to Tavily."
        ) from None


    sources = []

    seen_urls = set()


    for item in data.get("results", []):

        url = item.get("url", "")

        parsed_url = urlparse(url)

        if parsed_url.scheme not in ("http", "https"):

            continue

        domain = parsed_url.hostname

        if not domain or url in seen_urls:

            continue

        seen_urls.add(url)


        source = {

            "source_id": len(sources) + 1,

            "title": item.get("title", "Untitled"),

            "url": url,

            "description": item.get("content", ""),

            "provider": domain,

            "search_engine": "Tavily",

            **build_article_fields(item.get("raw_content")),

            "relevance_score": item.get("score"),

            "published_date": item.get("published_date"),

            "verification_status": "Unverified"

        }

        sources.append(source)


    return sources


# TEST WEB SEARCH ENGINE

if __name__ == "__main__":

    claim = input("Enter claim: ").strip()

    try:

        sources = search_web(claim)

        print(json.dumps(
            sources,
            indent=4,
            ensure_ascii=False
        ))

        print("\nTotal sources found:", len(sources))

    except Exception as error:

        print("Search failed:", error)
