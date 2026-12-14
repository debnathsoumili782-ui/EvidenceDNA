
from pathlib import Path
from copy import copy
from functools import lru_cache

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.platypus import Paragraph


# =====================================
# EVIDENCEDNA MULTILINGUAL PDF FONTS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

FONT_DIR = BASE_DIR / "static" / "fonts" / "hind"

REGULAR_FONT = "EvidenceBengali"

BOLD_FONT = "EvidenceBengaliBold"


# =====================================
# REGISTER FONTS
# =====================================

@lru_cache(maxsize=1)
def register_pdf_fonts():

    regular_path = (
        FONT_DIR / "HindSiliguri-Regular.ttf"
    )

    bold_path = (
        FONT_DIR / "HindSiliguri-Bold.ttf"
    )

    if not regular_path.is_file():

        raise FileNotFoundError(
            "Hind Siliguri Regular font not found."
        )

    if not bold_path.is_file():

        raise FileNotFoundError(
            "Hind Siliguri Bold font not found."
        )


    # REGULAR FONT

    regular = TTFont(
        REGULAR_FONT,
        str(regular_path)
    )

    regular.shapable = True

    pdfmetrics.registerFont(regular)


    # BOLD FONT

    bold = TTFont(
        BOLD_FONT,
        str(bold_path)
    )

    bold.shapable = True

    pdfmetrics.registerFont(bold)


    # FONT FAMILY

    pdfmetrics.registerFontFamily(

        REGULAR_FONT,

        normal=REGULAR_FONT,

        bold=BOLD_FONT,

        italic=REGULAR_FONT,

        boldItalic=BOLD_FONT

    )

    pdfmetrics.registerFontFamily(

        BOLD_FONT,

        normal=BOLD_FONT,

        bold=BOLD_FONT,

        italic=BOLD_FONT,

        boldItalic=BOLD_FONT

    )

    return True


# =====================================
# DETECT BENGALI CHARACTERS
# =====================================

def contains_bengali(text):

    return any(

        "\u0980" <= character <= "\u09FF"

        for character in str(text)

    )


# =====================================
# MULTILINGUAL PARAGRAPH RENDERING
# =====================================

def bilingual_paragraph(
    text,
    style=None,
    *args,
    **kwargs
):

    if style is None:

        style = getSampleStyleSheet()["Normal"]


    # KEEP EXISTING ENGLISH DESIGN

    if not contains_bengali(text):

        return Paragraph(
            text,
            style,
            *args,
            **kwargs
        )


    # REGISTER BENGALI FONTS

    register_pdf_fonts()


    # PRESERVE EXISTING STYLE SETTINGS

    updated_style = copy(style)


    # SELECT REGULAR OR BOLD FONT

    if "bold" in style.fontName.lower():

        updated_style.fontName = BOLD_FONT

    else:

        updated_style.fontName = REGULAR_FONT


    # ENABLE BENGALI TEXT SHAPING

    updated_style.shaping = 1


    # IMPROVE BENGALI LINE SPACING

    updated_style.leading = max(

        style.leading,

        style.fontSize * 1.6

    )


    return Paragraph(

        text,

        updated_style,

        *args,

        **kwargs

    )
