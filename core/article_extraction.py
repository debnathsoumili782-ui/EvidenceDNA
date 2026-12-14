
import hashlib

from datetime import datetime, timezone


# =====================================
# ARTICLE EXTRACTION ENGINE
# =====================================

MAX_ARTICLE_CHARACTERS = 30000


def build_article_fields(raw_content):

    # HANDLE UNAVAILABLE CONTENT

    if not isinstance(raw_content, str):

        raw_content = ""

    raw_content = raw_content.strip()


    if not raw_content:

        return {

            "article_text": "",

            "article_word_count": 0,

            "article_character_count": 0,

            "article_hash": None,

            "article_truncated": False,

            "extraction_status": "Snippet Only",

            "extracted_at": None

        }


    # LIMIT STORED ARTICLE SIZE

    truncated = (
        len(raw_content) > MAX_ARTICLE_CHARACTERS
    )

    article_text = raw_content[
        :MAX_ARTICLE_CHARACTERS
    ]


    # GENERATE ARTICLE FINGERPRINT

    article_hash = hashlib.sha256(

        article_text.encode("utf-8")

    ).hexdigest()


    # ARTICLE METADATA

    return {

        "article_text": article_text,

        "article_word_count":
            len(article_text.split()),

        "article_character_count":
            len(article_text),

        "article_hash": article_hash,

        "article_truncated": truncated,

        "extraction_status": "Extracted",

        "extracted_at":
            datetime.now(timezone.utc).isoformat()

    }

# =====================================
# ARTICLE-BASED EVIDENCE PREPARATION
# =====================================

MAX_SNIPPET_LENGTH = 2500

MAX_AI_ARTICLE_LENGTH = 6000

EVIDENCE_SEPARATOR = "\n\n--- ARTICLE TEXT ---\n\n"


def build_evidence_text(source):

    snippet = source.get("description") or ""

    article = source.get("article_text") or ""


    snippet = snippet[:MAX_SNIPPET_LENGTH]

    article = article[:MAX_AI_ARTICLE_LENGTH]


    if snippet and article:

        return (
            snippet
            + EVIDENCE_SEPARATOR
            + article
        )


    return article or snippet


# VALIDATE QUOTATION AGAINST SUPPLIED TEXT

def quote_in_prepared_text(text, quote):

    if not isinstance(quote, str):
        return False

    if not quote.strip():
        return False


    return any(

        quote in segment

        for segment in text.split(
            EVIDENCE_SEPARATOR
        )

    )


def quote_in_evidence(source, quote):

    return quote_in_prepared_text(

        build_evidence_text(source),

        quote

    )
