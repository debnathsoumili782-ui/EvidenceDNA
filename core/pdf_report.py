
import re

from io import BytesIO
from xml.sax.saxutils import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Spacer,
    HRFlowable,
    PageBreak
)
from core.pdf_fonts import bilingual_paragraph as Paragraph
from reportlab.graphics.shapes import (
    Drawing,
    Rect,
    String,
    Line
)


# =====================================
# PDF FORENSIC REPORT ENGINE
# =====================================

PRIMARY = colors.HexColor("#0D9488")
DARK = colors.HexColor("#0F172A")
MUTED = colors.HexColor("#64748B")
LOGO_PATH = (
    Path(__file__).resolve().parent.parent
    / "static"
    / "logo.png"
)


# =====================================
# PDF EVIDENCE NETWORK GRAPH
# =====================================

def build_evidence_graph(report):

    verification = report.get("verification") or {}

    weighted = verification.get(
        "weighted_analysis"
    ) or {}

    independence = weighted.get(
        "source_independence"
    ) or {}

    groups = independence.get("groups", [])

    if not groups:
        return None


    assessments = {

        item["source_id"]: item

        for item in verification.get(
            "source_analysis", []
        )

    }


    # GRAPH DIMENSIONS

    width = 460

    row_heights = [

        43 + 34 * (
            max(1, (len(group["source_ids"]) + 3) // 4)
            - 1
        )

        for group in groups

    ]

    height = 95 + sum(row_heights)

    drawing = Drawing(width, height)


    # GRAPH COLOURS

    teal = colors.HexColor("#0D9488")

    purple = colors.HexColor("#818CF8")

    green = colors.HexColor("#16A34A")

    red = colors.HexColor("#DC2626")

    gray = colors.HexColor("#94A3B8")

    dark = colors.HexColor("#0F172A")


    # BACKGROUND

    drawing.add(Rect(

        0, 0, width, height,

        rx=10,

        ry=10,

        fillColor=colors.HexColor("#F8FAFC"),

        strokeColor=colors.HexColor("#CBD5E1")

    ))


    # DRAW CONNECTION

    def connect(x1, y1, x2, y2):

        drawing.add(Line(

            x1, y1, x2, y2,

            strokeColor=gray,

            strokeWidth=0.8

        ))


    # DRAW GRAPH NODE

    def node(
        x, y, w, h,
        title, subtitle,
        background, border
    ):

        drawing.add(Rect(

            x, y, w, h,

            rx=5,

            ry=5,

            fillColor=background,

            strokeColor=border,

            strokeWidth=0.8

        ))

        drawing.add(String(

            x + w / 2,

            y + h / 2 + 3,

            title,

            fontName="Helvetica-Bold",

            fontSize=8,

            fillColor=dark,

            textAnchor="middle"

        ))

        drawing.add(String(

            x + w / 2,

            y + h / 2 - 7,

            subtitle,

            fontName="Helvetica",

            fontSize=7,

            fillColor=dark,

            textAnchor="middle"

        ))


    # MAIN CLAIM NODE

    node(

        25, height - 46,

        180, 34,

        "INVESTIGATED CLAIM",

        verification.get("verdict", "Unassessed"),

        colors.HexColor("#CCFBF1"),

        teal

    )


    # MAIN CONNECTION LINE

    connect(
        25, height - 29,
        13, height - 29
    )

    top = height - 62

    last_group_y = (
        top - sum(row_heights[:-1]) - 20
    )

    connect(
        13, height - 29,
        13, last_group_y
    )


    # EVIDENCE GROUPS

    for group, row_height in zip(
        groups, row_heights
    ):

        group_y = top - 35

        group_center = top - 20

        connect(
            13, group_center,
            25, group_center
        )

        node(

            25, group_y,

            110, 30,

            group["group_id"],

            f'{group["source_count"]} source(s)',

            colors.HexColor("#EEF2FF"),

            purple

        )


        # INDIVIDUAL SOURCE NODES

        for index, source_id in enumerate(
            group["source_ids"]
        ):

            column = index % 4

            row = index // 4

            x = 165 + column * 71

            y = top - 36 - row * 34

            bus_y = y + 31

            assessment = assessments.get(
                source_id, {}
            )

            classification = assessment.get(
                "classification", "Unassessed"
            )


            # CLASSIFICATION COLOURS

            if classification == "Supporting":

                background = colors.HexColor(
                    "#DCFCE7"
                )

                border = green

            elif classification == "Contradicting":

                background = colors.HexColor(
                    "#FEE2E2"
                )

                border = red

            else:

                background = colors.HexColor(
                    "#E2E8F0"
                )

                border = gray


            # CONNECT GROUP TO SOURCE

            connect(
                135, group_center,
                150, group_center
            )

            connect(
                150, group_center,
                150, bus_y
            )

            connect(
                150, bus_y,
                x + 32.5, bus_y
            )

            connect(
                x + 32.5, bus_y,
                x + 32.5, y + 24
            )


            # SOURCE NODE

            node(

                x, y,

                65, 24,

                f"SRC-{source_id:02d}",

                classification,

                background,

                border

            )


        top -= row_height


    # GRAPH LEGEND

    legend = [

        ("Supporting", green, 25),

        ("Contradicting", red, 165),

        ("Other / Unassessed", gray, 305)

    ]


    for label, color, x in legend:

        drawing.add(Rect(

            x, 13, 8, 8,

            fillColor=color,

            strokeColor=None

        ))

        drawing.add(String(

            x + 13, 14,

            label,

            fontName="Helvetica",

            fontSize=8,

            fillColor=dark

        ))


    return drawing

def generate_pdf_report(report):

    buffer = BytesIO()

    investigation_id = report["investigation_id"]

    document = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=20 * mm,

        leftMargin=20 * mm,

        topMargin=25 * mm,

        bottomMargin=22 * mm,

        title=f"EvidenceDNA ED-{investigation_id:03d}",

        author="EvidenceDNA"

    )


    # DOCUMENT STYLES

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(

        name="ReportTitle",

        fontName="Helvetica-Bold",

        fontSize=30,

        leading=36,

        textColor=PRIMARY,

        spaceAfter=12

    ))

    styles.add(ParagraphStyle(

        name="SectionHeading",

        fontName="Helvetica-Bold",

        fontSize=16,

        leading=22,

        textColor=PRIMARY,

        spaceBefore=20,

        spaceAfter=12,

        keepWithNext=True

    ))

    styles.add(ParagraphStyle(

        name="ReportBody",

        fontName="Helvetica",

        fontSize=10,

        leading=16,

        textColor=DARK,

        spaceAfter=8,

        splitLongWords=True

    ))

    styles.add(ParagraphStyle(

        name="ReportQuote",

        parent=styles["ReportBody"],

        backColor=colors.HexColor("#F0FDFA"),

        borderColor=PRIMARY,

        borderWidth=0.5,

        borderPadding=10,

        spaceBefore=8,

        spaceAfter=14

    ))

    story = []


    # SAFE TEXT HANDLING

    def safe(value):

        text = str(
            value if value is not None
            else "Unavailable"
        )

        text = re.sub(
            r"[\x00-\x08\x0b\x0c\x0e-\x1f]",
            "",
            text
        )

        return escape(text).replace(
            "\n", "<br/>"
        )


    def paragraph(text, style="ReportBody"):

        story.append(

            Paragraph(
                safe(text),
                styles[style]
            )

        )


    def field(label, value):

        story.append(

            Paragraph(

                f"<b>{safe(label)}:</b> {safe(value)}",

                styles["ReportBody"]

            )

        )


    def heading(text):

        paragraph(text, "SectionHeading")


    def divider():

        story.append(Spacer(1, 8))

        story.append(HRFlowable(

            width="100%",

            thickness=0.5,

            color=colors.HexColor("#CBD5E1")

        ))

        story.append(Spacer(1, 8))


    # =================================
    # INVESTIGATION OVERVIEW
    # =================================

    paragraph("EvidenceDNA", "ReportTitle")

    paragraph("DIGITAL INFORMATION FORENSIC REPORT")

    divider()

    field(
        "Investigation ID",
        f"ED-{investigation_id:03d}"
    )

    field("Saved at", report.get("saved_at"))

    heading("01. Investigated Claim")

    paragraph(report.get("claim"))

    field(
        "SHA-256 Claim Fingerprint",
        report.get("claim_id")
    )

    field("Word Count", report.get("word_count"))

    field(
        "Character Count",
        report.get("character_count")
    )


    # =================================
    # AI VERIFICATION
    # =================================

    verification = report.get("verification") or {}

    heading("02. AI Forensic Analysis")

    field("Verdict", report.get("status"))

    if not verification:

        paragraph(
            report.get("verification_error")
            or "Verification unavailable."
        )

    else:

        field("AI Model", verification.get("model"))

        field(
            "Analyzed Sources",
            verification.get("analyzed_sources")
        )

        field(
            "Supporting Sources",
            verification.get("supporting_sources")
        )

        field(
            "Contradicting Sources",
            verification.get("contradicting_sources")
        )


    # =================================
    # WEIGHTED EVIDENCE
    # =================================

    weighted = verification.get(
        "weighted_analysis"
    ) or {}

    heading("03. Weighted Evidence Analysis")

    if weighted:

        field(
            "Supporting Weight",
            weighted.get("support_score")
        )

        field(
            "Contradicting Weight",
            weighted.get("contradiction_score")
        )

        field(
            "Supporting Publishers",
            weighted.get("supporting_publishers")
        )

        field(
            "Contradicting Publishers",
            weighted.get("contradicting_publishers")
        )

        field(
            "Conflicting Evidence",
            weighted.get("conflicting_evidence")
        )

    else:

        paragraph("Weighted analysis unavailable.")


    # =================================
    # SOURCE INDEPENDENCE
    # =================================

    independence = weighted.get(
        "source_independence"
    ) or {}

    heading("04. Source Independence Analysis")

    if independence:

        field(
            "Total Sources",
            independence.get("total_sources")
        )

        field(
            "Evidence Groups",
            independence.get("evidence_group_count")
        )

        field(
            "Supporting Groups",
            independence.get("supporting_groups")
        )

        field(
            "Grouped Source Reduction",
            independence.get("grouped_source_reduction")
        )

        for group in independence.get("groups", []):

            field(

                group["group_id"],

                ", ".join(group["publishers"])
                + " | Sources: "
                + ", ".join(
                    map(str, group["source_ids"])
                )

            )

    else:

        paragraph("Source grouping unavailable.")


    # =================================
    # INFORMATION ORIGIN
    # =================================

    origin = verification.get(
        "origin_analysis"
    ) or {}

    heading("05. Information Origin Tracing")

    if origin:

        field("Dated Sources", origin.get("dated_sources"))

        field("Unknown Dates", origin.get("unknown_date_count"))

        field("Invalid Dates", origin.get("invalid_date_count"))

        for label, key in [

            (
                "Earliest Retrieved Source",
                "earliest_retrieved_source"
            ),

            (
                "Earliest Supporting Source",
                "earliest_supporting_source"
            ),

            (
                "Earliest Contradicting Source",
                "earliest_contradicting_source"
            )

        ]:

            candidate = origin.get(key)

            if candidate:

                field(
                    label,
                    candidate["publication_date"]
                )

                for source in candidate["sources"]:

                    paragraph(source.get("title"))

            else:

                field(label, "Unavailable")


        heading("Publication Timeline")

        for entry in origin.get(
            "publication_timeline", []
        ):

            field(

                entry["publication_date"],

                entry.get("title", "")
                + " | "
                + entry.get("classification", "")

            )

    else:

        paragraph("Origin analysis unavailable.")


    # =================================
    # MUTATION DETECTION
    # =================================

    mutation = verification.get(
        "mutation_analysis"
    ) or {}

    heading("06. Information Mutation Analysis")

    if mutation:

        field(
            "Evidence Comparisons",
            mutation.get("total_comparisons")
        )

        field(
            "Wording Variations",
            mutation.get("wording_variations")
        )

        field(
            "Exact Matches",
            mutation.get("exact_matches")
        )

        field(
            "Date Variations",
            mutation.get("date_variations")
        )

        field(
            "Numerical Variations",
            mutation.get("numerical_variations")
        )

        field(
            "Classification Conflicts",
            mutation.get("classification_conflicts")
        )


        for comparison in mutation.get(
            "comparisons", []
        ):

            divider()

            field(

                "Source Comparison",

                f"SRC-{comparison['reference_source_id']:02d}"
                + " vs "
                + f"SRC-{comparison['compared_source_id']:02d}"

            )

            field(

                "Variation Type",

                ", ".join(
                    comparison.get("variation_types", [])
                )

            )

            field(

                "Wording Similarity",

                f"{comparison['wording_similarity'] * 100:.2f}%"

            )

            field(
                "Reference Quotation",
                comparison.get("reference_quote")
            )

            field(
                "Compared Quotation",
                comparison.get("compared_quote")
            )

    else:

        paragraph("Mutation analysis unavailable.")


    # =================================
    # EVIDENCE NETWORK GRAPH
    # =================================

    evidence_graph = build_evidence_graph(report)

    if evidence_graph is not None:

        story.append(PageBreak())

        heading("Evidence Network Graph")

        paragraph(
            "Visual representation of the claim, "
            "estimated evidence groups and associated sources."
        )

        story.append(evidence_graph)

        story.append(Spacer(1, 12))

        paragraph(
            "Connections represent investigation membership "
            "and estimated source grouping. They do not prove "
            "information transmission, copying or "
            "causal relationships."
        )

    # =================================
    # INDIVIDUAL SOURCE EVIDENCE
    # =================================

    story.append(PageBreak())

    heading("07. Discovered Sources")

    assessments = {

        item["source_id"]: item

        for item in verification.get(
            "source_analysis", []
        )

    }

    profiles = {

        item["source_id"]: item

        for item in weighted.get(
            "source_credibility", []
        )

    }


    for source in report.get("sources", []):

        source_id = source["source_id"]

        assessment = assessments.get(source_id, {})

        profile = profiles.get(source_id, {})

        heading(f"SRC-{source_id:02d}")

        field("Title", source.get("title"))

        field("URL", source.get("url"))

        field("Publisher", profile.get(
            "publisher", source.get("provider")
        ))

        field(
            "Classification",
            assessment.get("classification")
        )

        field("Category", profile.get("category"))

        field(
            "Credibility Weight",
            profile.get("weight")
        )

        field(
            "Evidence Group",
            profile.get("evidence_group")
        )

        field(
            "Reported Publication Date",
            source.get("published_date")
        )

        field(
            "Article Fingerprint",
            source.get("article_hash")
        )

        field(
            "Article Word Count",
            source.get("article_word_count")
        )

        field(
            "AI Reasoning",
            assessment.get("reason")
        )


        if (

            assessment.get("classification")
            in ("Supporting", "Contradicting")

            and assessment.get("evidence_quote")

        ):

            paragraph(
                "Reported Evidence Quotation:"
            )

            paragraph(

                assessment["evidence_quote"],

                "ReportQuote"

            )

        divider()


    # =================================
    # LIMITATIONS
    # =================================

    heading("08. Methodology and Limitations")

    paragraph(

        "This report contains automated analysis of "
        "retrieved information. AI classifications and "
        "credibility weights are heuristic estimates."

    )

    paragraph(

        "Source grouping does not prove independence "
        "or copying. Reported publication dates do not "
        "establish the original source of information."

    )

    paragraph(

        "Detected wording, date and numerical variations "
        "do not establish deliberate misinformation."

    )

    paragraph(

        "Article fingerprints identify stored text, "
        "not independently authenticated webpages."

    )

    paragraph(

        "This report is not a substitute for independent "
        "fact-checking or professional forensic review."

    )


    # =================================
    # PAGE HEADER AND FOOTER
    # =================================

    def decorate_page(canvas, doc):

        canvas.saveState()

        width, height = A4

        canvas.setFillColor(PRIMARY)

        canvas.setFont("Helvetica-Bold", 11)

        if LOGO_PATH.is_file():

            canvas.drawImage(
                str(LOGO_PATH),
                20 * mm,
                height - 16 * mm,
                width=9 * mm,
                height=9 * mm,
                preserveAspectRatio=True,
                mask="auto"
            )

        canvas.setFont("Helvetica-Bold", 14)

        canvas.setFillColor(DARK)

        canvas.drawString(
            32 * mm,
            height - 13 * mm,
            "Evidence"
        )

        text_width = canvas.stringWidth(
            "Evidence",
            "Helvetica-Bold",
            14
        )

        canvas.setFillColor(PRIMARY)

        canvas.drawString(
            32 * mm + text_width,
            height - 13 * mm,
            "DNA"
        )

        canvas.setStrokeColor(PRIMARY)

        canvas.line(

            20 * mm,

            height - 17 * mm,

            width - 20 * mm,

            height - 17 * mm

        )

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(MUTED)

        canvas.drawString(

            20 * mm,

            12 * mm,

            f"Investigation ED-{investigation_id:03d}"

        )

        canvas.drawRightString(

            width - 20 * mm,

            12 * mm,

            f"Page {doc.page}"

        )

        canvas.restoreState()


    document.build(

        story,

        onFirstPage=decorate_page,

        onLaterPages=decorate_page

    )

    buffer.seek(0)

    return buffer
