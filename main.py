
from flask import Flask, render_template, request, jsonify
from core.multi_source import (
    collect_sources,
    collect_bilingual_sources
)
from core.ai_verification import (
    verify_claim,
    GeminiAPIError
)
from core.claim_extraction import (
    extract_claims,
    translate_search_claim
)

import re
import hashlib
import sqlite3
from core.database import delete_investigation
from core.origin_tracing import trace_information_origin
from core.mutation_detection import detect_mutations
from core.security import configure_security
from core.correction_engine import build_correction

from core.paragraph_storage import (
    initialize_paragraph_storage,
    save_paragraph_report,
    get_paragraph_report,
    get_paragraph_history,
    delete_paragraph_report
)

from core.paragraph_report import (
    build_paragraph_report
)
from core.paragraph_pdf import generate_paragraph_pdf
from flask import send_file

from core.pdf_report import generate_pdf_report

from core.database import (
    initialize_database,
    save_investigation,
    get_investigations,
    initialize_report_storage,
    save_evidence_report,
    get_evidence_report
)


from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
configure_security(app)

app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


# INITIALIZE DATABASE

initialize_database()
initialize_report_storage()
initialize_paragraph_storage()

# HOMEPAGE

@app.route("/")
def home():

    return render_template("index.html")


# CLAIM ANALYSIS API


@app.route("/api/analyze", methods=["POST"])
def analyze():

    # =====================================
    # INPUT VALIDATION
    # =====================================

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request data."
        }), 400

    claim = data.get("claim")

    if not isinstance(claim, str):

        return jsonify({
            "error": "Invalid claim."
        }), 400

    claim = claim.strip()

    if len(claim) < 10:

        return jsonify({
            "error": "Claim is too short."
        }), 400

    if len(claim) > 5000:

        return jsonify({
            "error": "Claim is too long."
        }), 400


    # =====================================
    # MULTILINGUAL SEARCH CLAIM
    # =====================================

    search_claim = data.get(
        "search_claim",
        claim
    )

    if not isinstance(search_claim, str):

        return jsonify({
            "error": "Invalid search claim."
        }), 400

    search_claim = search_claim.strip()

    if not search_claim:

        return jsonify({
            "error": "Search claim cannot be empty."
        }), 400

    if len(search_claim) > 5000:

        return jsonify({
            "error": "Search claim is too long."
        }), 400


    # =====================================
    # AUTOMATIC BILINGUAL SEARCH
    # =====================================

    translation_warning = None

    if (

        re.search(r"[\u0980-\u09FF]", claim)

        and search_claim.casefold() == claim.casefold()

    ):

        try:

            search_claim = translate_search_claim(
                claim
            )

        except Exception:

            app.logger.warning(
                "Automatic search translation unavailable."
            )

            search_claim = claim

            translation_warning = (
                "English search translation unavailable. "
                "Using original-language search."
            )


    # =====================================
    # CLAIM FINGERPRINT
    # =====================================

    claim_id = hashlib.sha256(
        claim.encode("utf-8")
    ).hexdigest()

    word_count = len(claim.split())

    character_count = len(claim)

    status = "Awaiting source investigation"


    # =====================================
    # SAVE INITIAL INVESTIGATION
    # =====================================

    try:

        investigation_id = save_investigation(
            claim,
            claim_id,
            word_count,
            character_count,
            status
        )

    except sqlite3.Error:

        app.logger.exception(
            "Investigation storage failed."
        )

        return jsonify({
            "error": "Unable to save investigation."
        }), 500


    # =====================================
    # BILINGUAL SOURCE DISCOVERY
    # =====================================

    try:

        discovery_result = collect_bilingual_sources(
            claim,
            search_claim
        )

    except Exception:

        app.logger.exception(
            "Source discovery failed."
        )

        discovery_result = {
            "sources": [],
            "total_sources": 0,
            "errors": ["Source discovery unavailable."],
            "search_queries": [claim, search_claim]
        }


    sources = discovery_result.get(
        "sources", []
    )

    discovery_warnings = list(
        discovery_result.get("errors") or []
    )

    if translation_warning:

        discovery_warnings.append(
            translation_warning
        )

    discovery_error = None

    if not sources and discovery_warnings:

        discovery_error = "Source discovery failed."


    # =====================================
    # AI FORENSIC VERIFICATION
    # =====================================

    verification = None

    verification_error = None

    if sources:

        try:

            verification = verify_claim(
                claim,
                sources
            )

        except GeminiAPIError as error:

            app.logger.warning(
                "Gemini request failed: %s",
                error.status_code
            )

            if error.status_code == 503:

                verification_error = (
                    "AI service is temporarily unavailable. "
                    "Please try reanalyzing later."
                )

            elif error.status_code == 429:

                verification_error = (
                    "AI request limit reached. "
                    "Please try again later."
                )

            elif error.status_code in (401, 403):

                verification_error = (
                    "AI service authentication failed."
                )

            else:

                verification_error = (
                    "AI verification could not be completed."
                )

        except Exception:

            app.logger.exception(
                "AI verification failed."
            )

            verification_error = (
                "AI verification is currently unavailable."
            )

    else:

        verification_error = (
            "No sources available for verification."
        )


    # =====================================
    # ORIGIN AND MUTATION ANALYSIS
    # =====================================

    if verification:

        try:

            verification["origin_analysis"] = (
                trace_information_origin(
                    sources,
                    verification
                )
            )

            verification["mutation_analysis"] = (
                detect_mutations(
                    sources,
                    verification
                )
            )

        except Exception:

            app.logger.exception(
                "Additional forensic analysis failed."
            )

            verification["forensic_warning"] = (
                "Additional forensic analysis incomplete."
            )

        status = verification.get(
            "verdict",
            "Insufficient Evidence"
        )

    else:

        status = "Verification unavailable"

    # EVIDENCE-BACKED CORRECTION

    correction = build_correction(
        sources,
        verification
    )
    # =====================================
    # PREPARE COMPLETE INVESTIGATION REPORT
    # =====================================

    investigation_report = {

        "investigation_id": investigation_id,

        "claim": claim,

        "search_claim": search_claim,

        "search_queries": discovery_result.get(
            "search_queries",
            [claim]
        ),

        "claim_id": claim_id,

        "word_count": word_count,

        "character_count": character_count,

        "status": status,

        "saved": True,

        "sources": sources,

        "total_sources": len(sources),

        "discovery_error": discovery_error,

        "discovery_warnings": discovery_warnings,

        "verification": verification,

        "correction": correction,

        "verification_error": verification_error,

        "report_saved": True

    }


    # =====================================
    # SAVE COMPLETE FORENSIC REPORT
    # =====================================

    try:

        save_evidence_report(
            investigation_id,
            investigation_report
        )

    except sqlite3.Error:

        app.logger.exception(
            "Report storage failed."
        )

        investigation_report["report_saved"] = False

        investigation_report["storage_error"] = (
            "Unable to save complete investigation report."
        )


    return jsonify(investigation_report)




# INVESTIGATION HISTORY API

@app.route("/api/history", methods=["GET"])
def history():

    try:

        investigations = get_investigations()

        return jsonify({

            "total": len(investigations),

            "investigations": investigations

        })

    except sqlite3.Error:

        return jsonify({
            "error": "Unable to retrieve history."
        }), 500

@app.route("/history")
def history_page():
    return render_template("history.html")
# RUN APPLICATION

@app.route(
    "/api/report/<int:investigation_id>",
    methods=["GET"]
)
def investigation_report(investigation_id):

    try:

        report = get_evidence_report(
            investigation_id
        )

        if report is None:

            return jsonify({
                "error": "Saved report not found."
            }), 404

        return jsonify(report)

    except sqlite3.Error:

        app.logger.exception(
            "Report retrieval failed"
        )

        return jsonify({
            "error": "Unable to retrieve report."
        }), 500


# SAVED REPORT VIEWER

@app.route("/report/<int:investigation_id>")
def report_page(investigation_id):

    return render_template("index.html")


# DELETE INVESTIGATION API

@app.route(
    "/api/history/<int:investigation_id>",
    methods=["DELETE"]
)
def delete_history_record(investigation_id):

    if request.headers.get(
        "X-EvidenceDNA-Action"
    ) != "delete-investigation":

        return jsonify({
            "error": "Invalid deletion request."
        }), 403

    try:

        deleted = delete_investigation(
            investigation_id
        )

        if not deleted:

            return jsonify({
                "error": "Investigation not found."
            }), 404

        return jsonify({

            "success": True,

            "message": "Investigation deleted."

        })

    except sqlite3.Error:

        app.logger.exception(
            "Investigation deletion failed"
        )

        return jsonify({
            "error": "Unable to delete investigation."
        }), 500


# =====================================
# PDF REPORT DOWNLOAD
# =====================================

@app.route(
    "/api/report/<int:investigation_id>/pdf"
)
def download_pdf_report(investigation_id):

    try:

        report = get_evidence_report(
            investigation_id
        )

        if report is None:

            return jsonify({

                "error":
                    "Saved report not found."

            }), 404


        pdf_buffer = generate_pdf_report(report)


        return send_file(

            pdf_buffer,

            mimetype="application/pdf",

            as_attachment=True,

            download_name=(
                f"EvidenceDNA_ED-"
                f"{investigation_id:03d}.pdf"
            )

        )

    except Exception:

        app.logger.exception(
            "PDF report generation failed"
        )

        return jsonify({

            "error":
                "Unable to generate PDF report."

        }), 500


# =====================================
# MULTILINGUAL CLAIM EXTRACTION API
# =====================================

@app.route("/api/extract-claims", methods=["POST"])
def extract_paragraph_claims():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request data."
        }), 400

    paragraph = data.get("paragraph")

    if not isinstance(paragraph, str):
        return jsonify({
            "error": "Invalid paragraph."
        }), 400

    paragraph = paragraph.strip()

    if len(paragraph) < 10:
        return jsonify({
            "error": "Paragraph is too short."
        }), 400

    if len(paragraph) > 5000:
        return jsonify({
            "error": "Maximum 5000 characters allowed."
        }), 400

    try:

        result = extract_claims(paragraph)

        return jsonify(result)

    except Exception:

        app.logger.exception(
            "Claim extraction failed."
        )

        return jsonify({
            "error": "Claim extraction is currently unavailable."
        }), 503


# =====================================
# CREATE CONSOLIDATED PARAGRAPH REPORT
# =====================================

@app.route("/api/paragraph-reports", methods=["POST"])
def create_paragraph_report():

    if request.headers.get(
        "X-EvidenceDNA-Action"
    ) != "save-paragraph-report":

        return jsonify({
            "error": "Invalid report creation request."
        }), 403

    if not request.is_json:

        return jsonify({
            "error": "JSON request required."
        }), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid report data."
        }), 400

    try:

        report = build_paragraph_report(

            paragraph=data.get(
                "original_paragraph"
            ),

            language=data.get(
                "language", "Unknown"
            ),

            claim_items=data.get(
                "claims"
            ),

            has_more=data.get(
                "has_more", False
            ),

            rejected_claims=data.get(
                "rejected_claims", 0
            )

        )

        paragraph_id = save_paragraph_report(
            report
        )

        saved_report = get_paragraph_report(
            paragraph_id
        )

        return jsonify(saved_report), 201

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception:

        app.logger.exception(
            "Paragraph report creation failed."
        )

        return jsonify({
            "error": "Unable to create paragraph report."
        }), 500


# =====================================
# RETRIEVE PARAGRAPH HISTORY
# =====================================

@app.route("/api/paragraph-reports", methods=["GET"])
def paragraph_history_api():

    try:

        reports = get_paragraph_history()

        return jsonify({

            "total": len(reports),

            "reports": reports

        })

    except Exception:

        app.logger.exception(
            "Paragraph history retrieval failed."
        )

        return jsonify({
            "error": "Unable to retrieve paragraph history."
        }), 500


# =====================================
# RETRIEVE INDIVIDUAL PARAGRAPH REPORT
# =====================================

@app.route(
    "/api/paragraph-reports/<int:paragraph_id>",
    methods=["GET"]
)
def paragraph_report_api(paragraph_id):

    try:

        report = get_paragraph_report(
            paragraph_id
        )

        if report is None:

            return jsonify({
                "error": "Paragraph report not found."
            }), 404

        return jsonify(report)

    except Exception:

        app.logger.exception(
            "Paragraph report retrieval failed."
        )

        return jsonify({
            "error": "Unable to retrieve paragraph report."
        }), 500


# =====================================
# DELETE PARAGRAPH REPORT
# =====================================

@app.route(
    "/api/paragraph-reports/<int:paragraph_id>",
    methods=["DELETE"]
)
def delete_paragraph_report_api(paragraph_id):

    if request.headers.get(
        "X-EvidenceDNA-Action"
    ) != "delete-paragraph-report":

        return jsonify({
            "error": "Invalid deletion request."
        }), 403

    try:

        deleted = delete_paragraph_report(
            paragraph_id
        )

        if not deleted:

            return jsonify({
                "error": "Paragraph report not found."
            }), 404

        return jsonify({

            "success": True,

            "message":
                "Paragraph report deleted successfully."

        })

    except Exception:

        app.logger.exception(
            "Paragraph report deletion failed."
        )

        return jsonify({
            "error": "Unable to delete paragraph report."
        }), 500


# =====================================
# PARAGRAPH HISTORY PAGE
# =====================================

@app.route("/paragraph-history")
def paragraph_history_page():

    reports = get_paragraph_history()

    return render_template(
        "paragraph_history.html",
        reports=reports
    )

# =====================================
# PROFESSIONAL PARAGRAPH REPORT VIEWER
# =====================================

@app.route("/paragraph-report/<int:paragraph_id>")
def paragraph_report_page(paragraph_id):

    report = get_paragraph_report(
        paragraph_id
    )

    if report is None:

        return jsonify({
            "error": "Paragraph report not found."
        }), 404

    return render_template(
        "paragraph_report.html",
        report=report
    )


# =====================================
# CONSOLIDATED PARAGRAPH PDF DOWNLOAD
# =====================================

@app.route(
    "/api/paragraph-reports/<int:paragraph_id>/pdf",
    methods=["GET"]
)
def download_paragraph_pdf(paragraph_id):

    try:

        report = get_paragraph_report(
            paragraph_id
        )

        if report is None:

            return jsonify({
                "error": "Paragraph report not found."
            }), 404

        pdf_buffer = generate_paragraph_pdf(
            report
        )

        return send_file(

            pdf_buffer,

            mimetype="application/pdf",

            as_attachment=True,

            download_name=(
                f"EvidenceDNA_{report['report_id']}.pdf"
            )

        )

    except Exception:

        app.logger.exception(
            "Paragraph PDF generation failed."
        )

        return jsonify({
            "error": "Unable to generate paragraph PDF."
        }), 500

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
