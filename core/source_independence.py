
import re

from itertools import combinations


# =====================================
# SOURCE INDEPENDENCE DETECTION
# =====================================

SIMILARITY_THRESHOLD = 0.75

MINIMUM_WORDS = 20

SHINGLE_SIZE = 5


# NORMALIZE TEXT

def normalize_text(text):

    return re.findall(
        r"[^\W_]+",
        (text or "").casefold()
    )


# CREATE WORD SHINGLES

def create_shingles(words):

    return {

        tuple(words[i:i + SHINGLE_SIZE])

        for i in range(
            len(words) - SHINGLE_SIZE + 1
        )

    }


# JACCARD SIMILARITY

def calculate_similarity(text_a, text_b):

    words_a = normalize_text(text_a)

    words_b = normalize_text(text_b)

    if min(len(words_a), len(words_b)) < MINIMUM_WORDS:

        return 0.0

    shingles_a = create_shingles(words_a)

    shingles_b = create_shingles(words_b)

    union = shingles_a | shingles_b

    if not union:
        return 0.0

    intersection = shingles_a & shingles_b

    return len(intersection) / len(union)


# GROUP POTENTIALLY DEPENDENT SOURCES

def analyze_independence(sources, profiles):

    parent = {

        source["source_id"]: source["source_id"]

        for source in sources

    }


    def find(source_id):

        while parent[source_id] != source_id:

            parent[source_id] = parent[
                parent[source_id]
            ]

            source_id = parent[source_id]

        return source_id


    def merge(first, second):

        parent[find(second)] = find(first)


    publisher_groups = {}

    similar_pairs = []


    # GROUP SAME PUBLISHER

    for source in sources:

        source_id = source["source_id"]

        publisher = profiles[source_id]["publisher"]

        publisher = publisher.removeprefix("www.")

        if publisher in publisher_groups:

            merge(
                publisher_groups[publisher],
                source_id
            )

        else:

            publisher_groups[publisher] = source_id


    # COMPARE SOURCE CONTENT

    for first, second in combinations(sources, 2):

        first_article = first.get("article_text") or ""

        second_article = second.get("article_text") or ""

        if (
                len(normalize_text(first_article)) >= MINIMUM_WORDS

                and

                len(normalize_text(second_article)) >= MINIMUM_WORDS
        ):

            first_text = first_article

            second_text = second_article

            comparison_basis = "Article Text"

        else:

            first_text = first.get("description", "")

            second_text = second.get("description", "")

            comparison_basis = "Search Snippet"

        similarity = calculate_similarity(

            first_text,

            second_text

        )

        if similarity >= SIMILARITY_THRESHOLD:

            merge(
                first["source_id"],
                second["source_id"]
            )

            similar_pairs.append({

                "source_a": first["source_id"],

                "source_b": second["source_id"],

                "similarity": round(similarity, 4),

                "comparison_basis": comparison_basis

            })


    # BUILD EVIDENCE GROUPS

    clusters = {}

    for source in sources:

        source_id = source["source_id"]

        root = find(source_id)

        clusters.setdefault(root, []).append(source_id)


    groups = []

    source_to_group = {}


    for index, members in enumerate(
        clusters.values(),
        start=1
    ):

        group_id = f"G-{index:03d}"

        publishers = sorted({

            profiles[source_id]["publisher"]
                .removeprefix("www.")

            for source_id in members

        })

        groups.append({

            "group_id": group_id,

            "source_ids": members,

            "source_count": len(members),

            "publishers": publishers

        })

        for source_id in members:

            source_to_group[source_id] = group_id


    return {

        "total_sources": len(sources),

        "evidence_group_count": len(groups),

        "grouped_source_reduction":
            len(sources) - len(groups),

        "similar_pairs": similar_pairs,

        "groups": groups,

        "source_to_group": source_to_group

    }
