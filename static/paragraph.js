
document.addEventListener("DOMContentLoaded", () => {

    // KEEP SAVED REPORT PAGES UNCHANGED

    if (window.location.pathname.startsWith("/report/")) {
        return;
    }

    const claimInput = document.getElementById("claim");
    const analyzeBtn = document.getElementById("analyze-btn");
    const result = document.getElementById("result");

    const selector = document.getElementById("analysis-mode-selector");
    const singleBtn = document.getElementById("single-mode-btn");
    const paragraphBtn = document.getElementById("paragraph-mode-btn");

    const panel = document.getElementById("paragraph-panel");
    const extractBtn = document.getElementById("extract-claims-btn");
    const verifyAllBtn = document.getElementById("verify-all-btn");

    const message = document.getElementById("paragraph-message");
    const summary = document.getElementById("paragraph-summary");
    const claimsContainer = document.getElementById("extracted-claims");

    if ([
        claimInput, analyzeBtn, result, selector,
        singleBtn, paragraphBtn, panel, extractBtn,
        verifyAllBtn, message, summary, claimsContainer
    ].some(element => !element)) {
        return;
    }

    let claims = [];
    let busy = false;
    let mode = "single";
    let language = "Unknown";
    let paragraphRun = null;
    let savedParagraphReport = null;

    const originalPlaceholder = claimInput.placeholder;


    // MODE SWITCHING

    function setMode(newMode) {

        if (busy) return;

        mode = newMode;

        const paragraphMode = mode === "paragraph";

        singleBtn.classList.toggle("active", !paragraphMode);
        paragraphBtn.classList.toggle("active", paragraphMode);

        singleBtn.setAttribute("aria-pressed", String(!paragraphMode));
        paragraphBtn.setAttribute("aria-pressed", String(paragraphMode));

        analyzeBtn.hidden = paragraphMode;
        result.hidden = paragraphMode;
        panel.hidden = !paragraphMode;

        claimInput.placeholder = paragraphMode
            ? "Enter a paragraph in Bengali or English..."
            : originalPlaceholder;
    }

    singleBtn.addEventListener("click", () => setMode("single"));

    paragraphBtn.addEventListener("click", () => setMode("paragraph"));


    // SAFE ELEMENT CREATION

    function createElement(tag, className, text) {

        const element = document.createElement(tag);

        element.className = className;
        element.textContent = text;

        return element;
    }


    // API REQUEST HELPER

    async function postJSON(url, payload, action) {

        const response = await fetch(url, {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-EvidenceDNA-Action": action
            },

            body: JSON.stringify(payload)
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {

            const error = new Error(
                data.error || `Request failed (${response.status})`
            );

            error.status = response.status;

            throw error;
        }

        return data;
    }


    // LOADING STATE

    function setBusy(value) {

        busy = value;

        extractBtn.disabled = value;
        singleBtn.disabled = value;
        paragraphBtn.disabled = value;

        claimInput.readOnly = value;

        renderClaims();
    }


    /* =====================================
       CONSOLIDATED PARAGRAPH DASHBOARD
    ===================================== */

    function renderConsolidatedSummary() {

        const container = document.getElementById(
            "consolidated-report"
        );

        if (!container) return;

        container.replaceChildren();

        if (claims.length === 0) return;


        // CALCULATE VERDICT STATISTICS

        const completed = claims.filter(
            claim => claim.finished
        ).length;

        const supported = claims.filter(
            claim => claim.status === "Supported"
        ).length;

        const contradicted = claims.filter(
            claim => claim.status === "Contradicted"
        ).length;

        const mixed = claims.filter(
            claim => claim.status === "Mixed Evidence"
        ).length;

        const insufficient = claims.filter(
            claim => claim.status === "Insufficient Evidence"
        ).length;

        const pending = claims.length - completed;

        const corrections = claims.filter(
            claim =>
                claim.report?.correction?.primary_correction
        ).length;

        const percentage = Math.round(
            completed / claims.length * 100
        );


        // DASHBOARD CONTAINER

        const dashboard = createElement(
            "div",
            "consolidated-dashboard",
            ""
        );

        dashboard.appendChild(
            createElement(
                "h3",
                "consolidated-heading",
                "CONSOLIDATED FORENSIC ANALYSIS"
            )
        );

        dashboard.appendChild(
            createElement(
                "p",
                "consolidated-subtitle",
                "Multilingual Paragraph Investigation"
            )
        );


        // STATISTICS GRID

        const statistics = [

            ["Total Claims", claims.length, "total"],

            ["Supported", supported, "supported"],

            ["Contradicted", contradicted, "contradicted"],

            ["Mixed Evidence", mixed, "mixed"],

            ["Insufficient", insufficient, "insufficient"],

            ["Pending", pending, "pending"]

        ];

        const grid = createElement(
            "div",
            "consolidated-stats-grid",
            ""
        );

        statistics.forEach(([label, value, type]) => {

            const stat = createElement(
                "div",
                `consolidated-stat ${type}`,
                ""
            );

            stat.appendChild(
                createElement(
                    "strong",
                    "consolidated-stat-value",
                    String(value)
                )
            );

            stat.appendChild(
                createElement(
                    "span",
                    "consolidated-stat-label",
                    label
                )
            );

            grid.appendChild(stat);

        });

        dashboard.appendChild(grid);


        // VERIFICATION PROGRESS

        dashboard.appendChild(
            createElement(
                "p",
                "consolidated-progress-label",
                `Verification Completion: ${percentage}%`
            )
        );

        const track = createElement(
            "div",
            "consolidated-progress-track",
            ""
        );

        const bar = createElement(
            "div",
            "consolidated-progress-bar",
            ""
        );

        bar.style.width = `${percentage}%`;

        track.appendChild(bar);

        dashboard.appendChild(track);


        // CORRECTION COUNT

        dashboard.appendChild(
            createElement(
                "p",
                "consolidated-correction-count",
                `${corrections} Evidence-Backed Corrections Available`
            )
        );


        // EXTRACTION LIMITATIONS

        if (paragraphRun?.has_more) {

            dashboard.appendChild(
                createElement(
                    "p",
                    "consolidated-notice",
                    "Additional claims may exist beyond the extraction limit."
                )
            );
        }

        if (paragraphRun?.rejected_claims > 0) {

            dashboard.appendChild(
                createElement(
                    "p",
                    "consolidated-notice",
                    `${paragraphRun.rejected_claims} extracted claims could not be validated.`
                )
            );
        }


        // REPORT GENERATION BUTTON

        const allSaved = claims.every(

            claim =>

                claim.finished &&

                claim.report?.report_saved === true &&

                Number.isInteger(
                    claim.report?.investigation_id
                ) &&

                claim.report.investigation_id > 0

        );

        const generateBtn = createElement(
            "button",
            "consolidated-generate-btn",
            savedParagraphReport
                ? "Consolidated Report Saved"
                : "Generate Consolidated Report"
        );

        generateBtn.type = "button";

        generateBtn.disabled =

            busy ||

            !allSaved ||

            !paragraphRun ||

            Boolean(savedParagraphReport);

        generateBtn.addEventListener(
            "click",
            saveConsolidatedReport
        );

        dashboard.appendChild(generateBtn);


        // SAVED REPORT INFORMATION

        if (savedParagraphReport) {

            dashboard.appendChild(
                createElement(
                    "p",
                    "consolidated-save-success",
                    `Report ${savedParagraphReport.report_id} saved successfully.`
                )
            );

            const reportLink = createElement(
                "a",
                "paragraph-report-link",
                "View Consolidated Report"
            );

            reportLink.href =
                `/paragraph-report/${savedParagraphReport.paragraph_id}`;

            reportLink.target = "_blank";

            reportLink.rel = "noopener noreferrer";

            dashboard.appendChild(reportLink);

            const pdfLink = createElement(
                "a",
                "paragraph-report-link",
                "↓ Download Consolidated PDF"
            );

            pdfLink.href =
                `/api/paragraph-reports/${savedParagraphReport.paragraph_id}/pdf`;

            dashboard.appendChild(pdfLink);

        } else if (!allSaved) {

            dashboard.appendChild(
                createElement(
                    "p",
                    "consolidated-subtitle",
                    "Complete verification and save every individual investigation to generate the report."
                )
            );
        }

        container.appendChild(dashboard);

    }


    /* =====================================
       SAVE CONSOLIDATED REPORT
    ===================================== */

    async function saveConsolidatedReport() {

        if (
            busy ||
            !paragraphRun ||
            savedParagraphReport ||
            claims.length === 0
        ) return;

        const allSaved = claims.every(

            claim =>

                claim.finished &&

                claim.report?.report_saved === true &&

                Number.isInteger(
                    claim.report?.investigation_id
                ) &&

                claim.report.investigation_id > 0

        );

        if (!allSaved) {

            message.textContent =
                "Complete all investigations first.";

            return;
        }


        setBusy(true);

        message.textContent =
            "Generating consolidated forensic report...";


        try {

            const payload = {

                ...paragraphRun,

                claims: claims.map(claim => ({

                    investigation_id:
                        claim.report.investigation_id,

                    original_claim:
                        claim.original_claim,

                    source_excerpt:
                        claim.source_excerpt

                }))

            };

            const data = await postJSON(

                "/api/paragraph-reports",

                payload,

                "save-paragraph-report"

            );

            savedParagraphReport = data;

            message.textContent =
                `Consolidated report ${data.report_id} saved successfully.`;

        } catch (error) {

            message.textContent = error.message;

        } finally {

            setBusy(false);

        }

    }

    // RENDER EXTRACTED CLAIMS

    function renderClaims() {

        summary.replaceChildren();
        claimsContainer.replaceChildren();

        const completed = claims.filter(
            claim => claim.finished
        ).length;

        if (claims.length > 0) {

            summary.appendChild(
                createElement(
                    "h3",
                    "paragraph-heading",
                    "Extracted Factual Claims"
                )
            );

            summary.appendChild(
                createElement(
                    "p",
                    "paragraph-language-note",
                    `${language} | ${completed}/${claims.length} verified`
                )
            );
        }

        const verdictColors = {
            "Supported": "supported",
            "Contradicted": "contradicted",
            "Mixed Evidence": "mixed",
            "Insufficient Evidence": "neutral",
            "Pending": "pending",
            "Verifying": "pending"
        };

        claims.forEach(claim => {

            const card = createElement(
                "article",
                "paragraph-claim-card",
                ""
            );

            const header = createElement(
                "div",
                "paragraph-claim-header",
                ""
            );

            header.appendChild(
                createElement(
                    "span",
                    "paragraph-claim-number",
                    `CLAIM ${String(claim.claim_id).padStart(2, "0")}`
                )
            );

            const colorClass =
                verdictColors[claim.status] || "neutral";

            header.appendChild(
                createElement(
                    "span",
                    `paragraph-status ${colorClass}`,
                    claim.status
                )
            );

            card.appendChild(header);

            card.appendChild(
                createElement(
                    "h4",
                    "paragraph-original-claim",
                    claim.original_claim
                )
            );

            card.appendChild(
                createElement(
                    "p",
                    "paragraph-english-claim",
                    claim.english_claim
                )
            );

            /* FORENSIC VERIFICATION ANIMATION */

            /* UNIVERSAL HYBRID VERIFICATION */

            if (claim.status === "Verifying") {

                card.appendChild(
                    window.EvidenceLoader.create("multi")
                );

            }

            if (claim.error) {

                card.appendChild(
                    createElement(
                        "p",
                        "paragraph-error",
                        claim.error
                    )
                );
            }

            if (claim.report) {
                window.renderEvidenceCorrection(card, claim.report);

                card.appendChild(
                    createElement(
                        "p",
                        "paragraph-language-note",
                        `${claim.report.total_sources || 0} sources retrieved`
                    )
                );

                const id = claim.report.investigation_id;

                if (
                    claim.report.report_saved &&
                    Number.isInteger(id) &&
                    id > 0
                ) {

                    const link = createElement(
                        "a",
                        "paragraph-report-link",
                        "View Full Investigation"
                    );

                    link.href = `/report/${id}`;
                    link.target = "_blank";
                    link.rel = "noopener";

                    card.appendChild(link);
                }
            }

            if (!claim.finished) {

                const button = createElement(
                    "button",
                    "paragraph-secondary-btn",
                    claim.error ? "Retry Verification" : "Verify Claim"
                );

                button.type = "button";
                button.disabled = busy;

                button.addEventListener(
                    "click",
                    () => verifyClaims([claim])
                );

                card.appendChild(button);
            }

            claimsContainer.appendChild(card);
        });

        verifyAllBtn.hidden = claims.length === 0;

        verifyAllBtn.disabled =
            busy || completed === claims.length;

        verifyAllBtn.textContent =

            claims.some(claim => claim.status === "Verifying")

                ? "Forensic Verification in Progress..."

                : claims.length > 0 &&
                  completed === claims.length

                    ? "Verification Complete"

                    : "Verify All Claims";

        renderConsolidatedSummary();
    }


    // EXTRACT FACTUAL CLAIMS

    async function extractParagraph() {

        if (busy) return;

        const paragraph = claimInput.value.trim();

        if (paragraph.length < 10 || paragraph.length > 5000) {

            message.textContent =
                "Enter between 10 and 5000 characters.";

            return;
        }

        claims = [];
        paragraphRun = null;
        savedParagraphReport = null;

        message.textContent = "Extracting factual claims...";

        setBusy(true);

        let extractionLoader = null;

        try {

            extractionLoader =
                window.EvidenceLoader.create("extract");

            message.after(extractionLoader);

            const data = await postJSON(
                "/api/extract-claims",
                { paragraph },
                "extract-claims"
            );

            language = data.language || "Unknown";
            paragraphRun = {

                original_paragraph:
                    data.original_paragraph || paragraph,

                language: language,

                has_more: data.has_more === true,

                rejected_claims:
                    Number(data.rejected_claims) || 0

            };

            claims = (data.claims || []).map(claim => ({

                ...claim,

                status: "Pending",

                finished: false,

                error: null,

                report: null
            }));

            const notices = [];

            notices.push(
                `${claims.length} factual claims extracted.`
            );

            if (data.has_more) {

                notices.push(
                    "Additional claims may exist. Split the remaining paragraph into smaller sections."
                );
            }

            if (data.rejected_claims) {

                notices.push(
                    `${data.rejected_claims} claims could not be validated.`
                );
            }

            if (claims.length > 0) {

                notices.push(
                    "Review the claims and translations before verification."
                );
            }

            message.textContent = notices.join(" ");

        } catch (error) {

            message.textContent = error.message;

        } finally {

            extractionLoader?.remove();

            setBusy(false);
        }
    }


    // INDIVIDUAL AND BATCH VERIFICATION

    async function verifyClaims(selectedClaims) {

        if (busy) return;

        setBusy(true);

        try {

            for (const claim of selectedClaims) {

                if (claim.finished) continue;

                claim.status = "Verifying";
                claim.error = null;

                message.textContent =
                    `Verifying claim ${claim.claim_id}...`;

                renderClaims();

                try {

                    const data = await postJSON(

                        "/api/analyze",

                        {
                            claim: claim.original_claim,
                            search_claim: claim.english_claim
                        },

                        "analyze-claim"
                    );

                    claim.report = data;

                    claim.status = data.status ||
                        "Verification unavailable";

                    if (
                        data.verification_error ||
                        claim.status === "Verification unavailable"
                    ) {

                        claim.error = data.verification_error ||
                            "Verification could not be completed.";

                        message.textContent =
                            "Verification paused. Retry the remaining claims.";

                        break;
                    }

                    claim.finished = true;

                    if (!data.report_saved) {

                        claim.error =
                            "Verified, but the report could not be saved.";
                    }

                } catch (error) {

                    claim.status = "Pending";
                    claim.error = error.message;

                    message.textContent = error.status === 429

                        ? "Request limit reached. Try the remaining claims later."

                        : "Verification paused because a request failed.";

                    break;

                } finally {

                    renderClaims();
                }
            }

            if (claims.every(claim => claim.finished)) {

                message.textContent =
                    "All extracted claims have been processed.";

            } else if (
                selectedClaims.every(claim => claim.finished)
            ) {

                message.textContent =
                    "Selected claim verification completed.";
            }


        } finally {

            setBusy(false);

        }

        // AUTOMATIC CONSOLIDATED REPORT SAVING

        if (

            claims.length > 0 &&
            paragraphRun &&
            !savedParagraphReport &&

            claims.every(claim =>
                claim.finished &&
                claim.report?.report_saved === true &&
                Number.isInteger(
                    claim.report?.investigation_id
                ) &&
                claim.report.investigation_id > 0
            )

        ) {

            await saveConsolidatedReport();

        }

    }


    // EVENT LISTENERS



    // EVENT LISTENERS

    extractBtn.addEventListener("click", extractParagraph);

    verifyAllBtn.addEventListener(
        "click",
        () => verifyClaims(claims)
    );

    claimInput.addEventListener("input", () => {

        if (!busy && (claims.length > 0 || paragraphRun)) {

            claims = [];

            paragraphRun = null;

            savedParagraphReport = null;

            message.textContent =
                "Input changed. Extract the factual claims again.";

            renderClaims();

        }

    });


    // INITIALIZE

    selector.hidden = false;

    setMode("single");

    renderClaims();

});
