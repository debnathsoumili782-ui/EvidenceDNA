
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Spacer,
    HRFlowable
)

from reportlab.graphics.shapes import (
    Drawing,
    Rect,
    String
)

from core.pdf_fonts import (
    bilingual_paragraph as Paragraph
)


# =====================================
# EVIDENCEDNA PDF CONFIGURATION
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

LOGO_PATH = BASE_DIR / "static" / "logo.png"

TEAL = colors.HexColor("#0D9488")

DARK = colors.HexColor("#1E293B")

MUTED = colors.HexColor("#64748B")

GREEN = colors.HexColor("#15803D")

RED = colors.HexColor("#DC2626")

YELLOW = colors.HexColor("#D97706")

BORDER = colors.HexColor("#CBD5E1")


# =====================================
# SAFE TEXT RENDERING
# =====================================

def safe_text(value):

    if value is None:
        return "Unavailable"

    text = str(value)

    text = "".join(
        character
        for character in text
        if ord(character) >= 32
        or character in "\n\t"
    )

    return escape(text).replace(
        "\n", "<br/>"
    )


# =====================================
# VERDICT DISTRIBUTION CHART
# =====================================

def build_verdict_chart(summary):

    drawing = Drawing(445, 155)

    total = max(
        summary.get("total_claims", 0),
        1
    )

    categories = [

        (
            "Supported",
            summary.get("supported", 0),
            GREEN
        ),

        (
            "Contradicted",
            summary.get("contradicted", 0),
            RED
        ),

        (
            "Mixed Evidence",
            summary.get("mixed_evidence", 0),
            YELLOW
        ),

        (
            "Insufficient Evidence",
            summary.get("insufficient_evidence", 0),
            MUTED
        )

    ]

    for index, (label, count, color) in enumerate(
        categories
    ):

        y = 125 - index * 34

        percentage = count / total * 100

        drawing.add(
            String(
                0,
                y + 4,
                label,
                fontName="Helvetica",
                fontSize=9,
                fillColor=DARK
            )
        )

        drawing.add(
            Rect(
                140,
                y,
                220,
                13,
                fillColor=colors.HexColor("#E2E8F0"),
                strokeColor=None
            )
        )

        if count > 0:

            drawing.add(
                Rect(
                    140,
                    y,
                    220 * count / total,
                    13,
                    fillColor=color,
                    strokeColor=None
                )
            )

        drawing.add(
            String(
                372,
                y + 3,
                f"{count} ({percentage:.1f}%)",
                fontName="Helvetica",
                fontSize=9,
                fillColor=color
            )
        )

    return drawing


# =====================================
# GENERATE CONSOLIDATED PDF
# =====================================

def generate_paragraph_pdf(report):

    buffer = BytesIO()

    report_id = report.get(
        "report_id", "PB-UNKNOWN"
    )

    summary = report.get("summary") or {}

    document = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        leftMargin=20 * mm,

        rightMargin=20 * mm,

        topMargin=25 * mm,

        bottomMargin=22 * mm,

        title=f"EvidenceDNA | {report_id}",

        author="EvidenceDNA"

    )


    # =====================================
    # PDF STYLES
    # =====================================

    title_style = ParagraphStyle(

        name="PBTitle",

        fontName="Helvetica-Bold",

        fontSize=28,

        leading=38,

        textColor=TEAL,

        spaceAfter=12

    )

    subtitle_style = ParagraphStyle(

        name="PBSubtitle",

        fontName="Helvetica",

        fontSize=11,

        leading=17,

        textColor=MUTED,

        spaceAfter=10

    )

    heading_style = ParagraphStyle(

        name="PBHeading",

        fontName="Helvetica-Bold",

        fontSize=16,

        leading=23,

        textColor=TEAL,

        spaceBefore=18,

        spaceAfter=12,

        keepWithNext=True

    )

    subheading_style = ParagraphStyle(

        name="PBSubheading",

        fontName="Helvetica-Bold",

        fontSize=12,

        leading=19,

        textColor=DARK,

        spaceBefore=12,

        spaceAfter=8,

        keepWithNext=True

    )

    body_style = ParagraphStyle(

        name="PBBody",

        fontName="Helvetica",

        fontSize=10,

        leading=17,

        textColor=DARK,

        spaceAfter=8,

        splitLongWords=True

    )

    quote_style = ParagraphStyle(

        name="PBQuote",

        fontName="Helvetica",

        fontSize=10,

        leading=18,

        textColor=DARK,

        backColor=colors.HexColor("#F0FDFA"),

        borderColor=colors.HexColor("#99F6E4"),

        borderWidth=0.5,

        borderPadding=10,

        spaceBefore=5,

        spaceAfter=12,

        splitLongWords=True

    )

    correction_style = ParagraphStyle(

        name="PBCorrection",

        fontName="Helvetica",

        fontSize=11,

        leading=19,

        textColor=GREEN,

        backColor=colors.HexColor("#F0FDF4"),

        borderColor=colors.HexColor("#BBF7D0"),

        borderWidth=0.5,

        borderPadding=10,

        spaceBefore=8,

        spaceAfter=12

    )

    fingerprint_style = ParagraphStyle(

        name="PBFingerprint",

        fontName="Helvetica",

        fontSize=9,

        leading=15,

        textColor=TEAL,

        backColor=colors.HexColor("#F1F5F9"),

        borderPadding=8,

        spaceAfter=12,

        splitLongWords=True

    )

    # COMPACT PDF LAYOUT

    body_style.leading = 14
    body_style.spaceAfter = 5

    heading_style.spaceBefore = 12
    heading_style.spaceAfter = 8

    subheading_style.spaceBefore = 9
    subheading_style.spaceAfter = 6

    quote_style.leading = 16
    quote_style.borderPadding = 8
    quote_style.spaceAfter = 8

    correction_style.leading = 18
    correction_style.borderPadding = 8
    correction_style.spaceAfter = 8

    fingerprint_style.spaceAfter = 8

    subtitle_style.spaceAfter = 7

    story = []


    # =====================================
    # HELPER FUNCTIONS
    # =====================================

    def paragraph(text, style=body_style):

        story.append(
            Paragraph(
                safe_text(text),
                style
            )
        )


    def field(label, value):

        story.append(
            Paragraph(

                f"<b>{safe_text(label)}:</b> "
                f"{safe_text(value)}",

                body_style

            )
        )


    def heading(text):

        paragraph(
            text,
            heading_style
        )


    def subheading(text):

        paragraph(
            text,
            subheading_style
        )


    def divider():

        story.append(
            Spacer(1, 6)
        )

        story.append(
            HRFlowable(

                width="100%",

                thickness=0.6,

                color=BORDER,

                spaceBefore=6,

                spaceAfter=12

            )
        )


    # =====================================
    # PAGE HEADER AND FOOTER
    # =====================================

    def decorate_page(canvas, doc):

        canvas.saveState()

        width, height = A4

        if LOGO_PATH.is_file():

            canvas.drawImage(

                str(LOGO_PATH),

                20 * mm,

                height - 17 * mm,

                width=9 * mm,

                height=9 * mm,

                mask="auto"

            )

        canvas.setFont(
            "Helvetica-Bold", 12
        )

        canvas.setFillColor(DARK)

        canvas.drawString(

            32 * mm,

            height - 13 * mm,

            "Evidence"

        )

        canvas.setFillColor(TEAL)

        canvas.drawString(

            32 * mm + canvas.stringWidth(
                "Evidence",
                "Helvetica-Bold",
                12
            ),

            height - 13 * mm,

            "DNA"

        )

        canvas.setStrokeColor(BORDER)

        canvas.line(

            20 * mm,

            height - 20 * mm,

            width - 20 * mm,

            height - 20 * mm

        )

        canvas.line(

            20 * mm,

            17 * mm,

            width - 20 * mm,

            17 * mm

        )

        canvas.setFont(
            "Helvetica", 9
        )

        canvas.setFillColor(MUTED)

        canvas.drawString(

            20 * mm,

            11 * mm,

            f"Consolidated Report {report_id}"

        )

        canvas.drawRightString(

            width - 20 * mm,

            11 * mm,

            f"Page {doc.page}"

        )

        canvas.restoreState()


    # =====================================
    # REPORT TITLE
    # =====================================

    paragraph(
        "EvidenceDNA",
        title_style
    )

    paragraph(

        "CONSOLIDATED DIGITAL INFORMATION "
        "FORENSIC REPORT",

        subtitle_style

    )

    field("Report ID", report_id)

    field(
        "Language",
        report.get("language")
    )

    field(
        "Created at",
        report.get("created_at")
    )


    # =====================================
    # 01. INVESTIGATION OVERVIEW
    # =====================================

    heading(
        "01. Investigation Overview"
    )

    field(
        "Total Claims",
        summary.get("total_claims", 0)
    )

    field(
        "Supported",
        summary.get("supported", 0)
    )

    field(
        "Contradicted",
        summary.get("contradicted", 0)
    )

    field(
        "Mixed Evidence",
        summary.get("mixed_evidence", 0)
    )

    field(
        "Insufficient Evidence",
        summary.get("insufficient_evidence", 0)
    )

    field(
        "Corrections Available",
        summary.get("corrections_available", 0)
    )

    field(
        "Total Source References",
        summary.get("total_source_references", 0)
    )

    field(
        "Unique Source URLs",
        summary.get("unique_source_urls", 0)
    )

    subheading(
        "Verdict Distribution"
    )

    story.append(
        build_verdict_chart(summary)
    )

    divider()


    # =====================================
    # 02. ORIGINAL PARAGRAPH
    # =====================================

    heading(
        "02. Original Investigated Paragraph"
    )

    paragraph(

        report.get("original_paragraph", ""),

        quote_style

    )

    subheading(
        "SHA-256 Paragraph Fingerprint"
    )

    paragraph(

        report.get("paragraph_hash"),

        fingerprint_style

    )

    if report.get("has_more"):

        paragraph(

            "Additional claims may exist "
            "beyond the extraction limit."

        )

    if report.get("rejected_claims", 0) > 0:

        field(

            "Rejected Claims",

            report["rejected_claims"]

        )

    divider()


    # =====================================
    # 03. INDIVIDUAL CLAIM ANALYSIS
    # =====================================

    heading(
        "03. Individual Claim Analysis"
    )

    for claim in report.get("claims", []):

        number = claim.get("claim_number", 0)

        claim_report_id = claim.get(
            "report_id", "Unknown"
        )

        subheading(

            f"Claim {number:02d} | "
            f"{claim_report_id}"

        )

        paragraph(

            claim.get("original_claim", ""),

            quote_style

        )

        english_claim = claim.get(
            "english_claim"
        )

        if (
            english_claim
            and english_claim !=
                claim.get("original_claim")
        ):

            field(
                "English Translation",
                english_claim
            )

        field(
            "Verdict",
            claim.get("status")
        )

        field(
            "Total Sources",
            claim.get("total_sources", 0)
        )

        field(
            "Supporting Sources",
            claim.get("supporting_sources", 0)
        )

        field(
            "Contradicting Sources",
            claim.get("contradicting_sources", 0)
        )

        subheading(
            "SHA-256 Claim Fingerprint"
        )

        paragraph(

            claim.get("claim_fingerprint"),

            fingerprint_style

        )


        # =================================
        # EVIDENCE-BACKED CORRECTION
        # =================================

        correction = (

            claim.get("correction") or {}

        ).get("primary_correction")

        if correction:

            subheading(
                "Evidence-Backed Correction"
            )

            paragraph(

                correction.get(
                    "suggested_correction"
                ) or
                "Review the contradicting evidence below.",

                correction_style

            )

            subheading(
                "Original Evidence Quotation"
            )

            paragraph(

                correction.get("evidence_quote"),

                quote_style

            )

            field(

                "Correction Source",

                correction.get("publisher")

            )

            field(

                "Source Category",

                correction.get("category")

            )

            field(

                "Source URL",

                correction.get("source_url")

            )

            paragraph(

                "AI-suggested correction based on "
                "retrieved evidence. "
                "Not independently verified.",

                subtitle_style

            )


        # =================================
        # INDIVIDUAL SOURCE REFERENCES
        # =================================

        subheading(
            "Source Evidence and References"
        )

        for source in claim.get("sources", []):

            source_id = source.get("source_id", 0)

            subheading(
                f"SRC-{source_id:02d}"
            )

            field(
                "Title",
                source.get("title")
            )

            field(
                "URL",
                source.get("url")
            )

            field(
                "Publisher / Category",
                f"{source.get('publisher', 'Unknown')} | "
                f"{source.get('category', 'Unknown')}"
            )

            field(
                "Classification / Weight",
                f"{source.get('classification', 'Unknown')} | "
                f"{source.get('credibility_weight', 0)}"
            )

            if source.get("reason"):

                field(

                    "AI Reasoning",

                    source["reason"]

                )

            if source.get("evidence_quote"):

                paragraph(

                    "Reported Evidence Quotation:"

                )

                paragraph(

                    source["evidence_quote"],

                    quote_style

                )

            divider()


    # =====================================
    # 04. METHODOLOGY AND LIMITATIONS
    # =====================================

    heading(
        "04. Methodology and Limitations"
    )

    paragraph(

        report.get("methodology", "")

    )

    for limitation in report.get(
        "limitations", []
    ):

        paragraph(
            f"- {limitation}"
        )

    paragraph(

        "- Bengali PDF text extraction may not "
        "perfectly preserve shaped Unicode characters."

    )

    paragraph(

        "This report is an automated evidence "
        "assessment and is not an independent "
        "factual certification.",

        subtitle_style

    )


    # =====================================
    # BUILD COMPLETE PDF
    # =====================================

    document.build(

        story,

        onFirstPage=decorate_page,

        onLaterPages=decorate_page

    )

    buffer.seek(0)

    return buffer
