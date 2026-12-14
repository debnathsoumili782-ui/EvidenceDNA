
const claimInput = document.getElementById("claim");
const analyzeButton = document.getElementById("analyze-btn");
const result = document.getElementById("result");
const investigation = document.querySelector(".investigation");


function showError(message) {

    result.className = "result-error";
    result.textContent = message;
}


function showLoading() {

    analyzeButton.disabled = true;

    analyzeButton.innerHTML =
        '<span class="spinner"></span> Analyzing Evidence...';


    result.className = "";
    result.textContent = "Processing your claim...";
    result.replaceChildren(
        window.EvidenceLoader.create("single")
    );
}


function stopLoading() {

    analyzeButton.disabled = false;

    analyzeButton.textContent = "Analyze Evidence";

    investigation.classList.remove("scanning");
}


async function analyzeClaim() {

    const claim = claimInput.value.trim();

    if (claim.length === 0) {

        showError("Please enter a claim to investigate.");

        claimInput.focus();

        return;
    }

    if (claim.length < 10) {

        showError("Please enter a more detailed claim.");

        return;
    }

    if (claim.length > 5000) {

        showError("Claim exceeds the 5000 character limit.");

        return;
    }

    showLoading();

    try {

        const response = await fetch("/api/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-EvidenceDNA-Action": "analyze-claim"
            },

            body: JSON.stringify({
                claim: claim
            })
        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Analysis failed."
            );
        }

        result.className = "result-success";
        result.textContent = "";

        const heading = document.createElement("h3");

        heading.textContent = "Claim Registered Successfully";

        const details = document.createElement("p");

        details.className = "result-details";

        details.textContent =
            `Claim ID: ${data.claim_id}\n` +
            `Words: ${data.word_count}\n` +
            `Characters: ${data.character_count}\n` +
            `Status: ${data.status}`;

        result.append(heading, details);
        if (data.report_saved) {

            renderPDFDownload(
                data.investigation_id
            );

        }
        renderVerification(
            data.verification,
            data.verification_error
        );
        window.renderEvidenceCorrection(result, data);

        renderSources(
            data.sources,
            data.discovery_error,
            data.discovery_warnings,
            data.verification
        );

    } catch (error) {

        showError(error.message);

    } finally {

        stopLoading();
    }
}


analyzeButton.addEventListener("click", analyzeClaim);

claimInput.addEventListener("keydown", function(event) {

    if (event.ctrlKey && event.key === "Enter") {

        event.preventDefault();

        if (!analyzeButton.disabled) {
            analyzeClaim();
        }
    }
});

// NAVIGATION ACTIVE STATE

const navLinks = document.querySelectorAll(".nav-link");

function updateActiveNavigation() {

    const currentSection =
        window.location.hash || "/";

    navLinks.forEach(link => {

        const isActive =
            link.getAttribute("href") === currentSection;

        link.classList.toggle("active", isActive);

    });
}

window.addEventListener(
    "hashchange",
    updateActiveNavigation
);

updateActiveNavigation();


// =================================
// AUTOMATIC SOURCE DISPLAY ENGINE
// =================================

function renderSources(
    sources,
    discoveryError,
    warnings = [],
    verification = null
) {

    const section = document.createElement("section");

    section.className = "discovered-sources";

    const heading = document.createElement("h2");

    heading.textContent = "Discovered Sources";

    section.appendChild(heading);
    if (!discoveryError && warnings.length > 0) {

        const warning = document.createElement("p");

        warning.className = "source-status";

        warning.textContent = warnings.join(" ");

        section.appendChild(warning);

    }

    if (discoveryError) {

        const message = document.createElement("p");

        message.className = "result-error";

        message.textContent = discoveryError;

        section.appendChild(message);

        result.appendChild(section);

        return;
    }


    const count = document.createElement("p");

    count.className = "source-count";

    count.textContent =
        `${sources.length} relevant sources found`;

    section.appendChild(count);


    if (sources.length === 0) {

        count.textContent =
            "No relevant sources found.";

    }


    sources.forEach((source, index) => {

        const card = document.createElement("article");

        card.className = "source-card";

        card.style.animationDelay =
            `${index * 0.12}s`;


        // SOURCE NUMBER

        const number = document.createElement("span");

        number.className = "source-number";

        number.textContent =
            `SOURCE ${String(index + 1).padStart(2, "0")}`;


        // VERIFICATION STATUS

        const status = document.createElement("span");

        status.className = "source-status";


        const assessment =
            verification?.source_analysis?.find(
                item => item.source_id === source.source_id
            );

        const classification =
            assessment?.classification || "Unverified";

        status.textContent = classification;

        status.dataset.classification = classification;



        // CARD HEADER

        const top = document.createElement("div");

        top.className = "source-top";

        top.append(number, status);


        // SOURCE TITLE

        const title = document.createElement("h3");

        title.textContent = source.title;


        // DESCRIPTION

        const description = document.createElement("p");

        description.className = "source-description";

        const sourceText = source.description || "";

            description.textContent =
                sourceText.length > 350
                    ? sourceText.slice(0, 350) + "..."
                    : sourceText;


        // SOURCE PROVIDER

        const provider = document.createElement("p");

        provider.className = "source-provider";

        provider.textContent =
            `Provider: ${source.provider}`;


        // EXTERNAL SOURCE LINK

        const link = document.createElement("a");

        link.className = "source-link";


        try {

            const url = new URL(source.url);

            if (
                ["https:", "http:"].includes(url.protocol) &&
                !url.username &&
                !url.password
            ) {

                link.href = url.href;

                link.target = "_blank";

                link.rel = "noopener noreferrer";

                link.textContent = "View Original Source ↗";

            } else {

                link.textContent = "Source link unavailable";

            }

        } catch {

            link.textContent = "Invalid source URL";

        }



        card.append(

            top,
            title,
            description,
            provider,
            link

        );

        // SOURCE CREDIBILITY PROFILE

        const profile =
            verification?.weighted_analysis
                ?.source_credibility
                ?.find(item =>
                    item.source_id === source.source_id
                );

        if (profile) {

            const credibility =
                document.createElement("div");

            credibility.className =
                "credibility-profile";

            const category =
                document.createElement("h4");

            category.textContent = profile.category;

            const publisher =
                document.createElement("p");

            publisher.textContent =
                `Publisher: ${profile.publisher}`;

            const weight =
                document.createElement("p");

            weight.className = "credibility-score";

            weight.textContent =
                `Assigned weight: ${
                    profile.weight.toFixed(2)
                }`;

            const track =
                document.createElement("div");

            track.className = "weight-track";

            const bar =
                document.createElement("div");

            bar.className =
                "weight-fill credibility-fill";

            bar.style.width =
                `${profile.weight * 100}%`;

            track.appendChild(bar);

            credibility.append(
                category,
                publisher,
                weight,
                track
            );

            card.insertBefore(credibility, link);

        }

        // SOURCE EVIDENCE GROUP

        const evidenceGroup =

            verification?.weighted_analysis
                ?.source_independence
                ?.source_to_group?.[source.source_id];


        if (evidenceGroup) {

            const groupBadge = document.createElement("div");

            groupBadge.className = "source-group-badge";

            groupBadge.textContent =
                `Evidence Group: ${evidenceGroup}`;

            card.insertBefore(groupBadge, link);

        }

        section.appendChild(card);

        // AI REASONING

        if (assessment) {

            const reasoning =
                document.createElement("div");

            reasoning.className = "ai-reasoning";

            const reasonLabel =
                document.createElement("h4");

            reasonLabel.textContent = "AI Reasoning";

            const reasonText =
                document.createElement("p");

            reasonText.textContent =
                assessment.reason || "No explanation available.";

            reasoning.append(reasonLabel, reasonText);


            // VALIDATED EVIDENCE QUOTATION

            if (assessment.evidence_quote) {

                const quote =
                    document.createElement("blockquote");

                quote.className = "evidence-quote";

                quote.textContent =
                    assessment.evidence_quote;

                reasoning.appendChild(quote);

            }

            card.insertBefore(reasoning, link);

        }


    });


    result.appendChild(section);

}

// =================================
// AI VERIFICATION DASHBOARD
// =================================

function renderVerification(report, error) {

    const panel = document.createElement("section");

    panel.className = "verification-panel";

    const label = document.createElement("div");

    label.className = "verification-label";

    label.textContent = "AI FORENSIC ANALYSIS";

    panel.appendChild(label);


    // ERROR HANDLING

    if (!report || error) {

        const message = document.createElement("p");

        message.className = "result-error";

        message.textContent =
            error || "Verification unavailable.";

        panel.appendChild(message);

        result.appendChild(panel);

        return;s

    }


    // FINAL VERDICT

    const verdict = document.createElement("h2");

    verdict.className = "verdict-title";

    verdict.textContent = report.verdict;

    verdict.dataset.verdict = report.verdict;

    panel.appendChild(verdict);


    // AI MODEL INFORMATION

    const model = document.createElement("p");

    model.className = "verification-model";

    model.textContent = `Powered by ${report.model}`;

    panel.appendChild(model);


    // VERIFICATION STATISTICS

    const stats = document.createElement("div");

    stats.className = "verification-stats";

    const supporting = report.supporting_sources || 0;

    const contradicting =
        report.contradicting_sources || 0;

    const analyzed = report.analyzed_sources || 0;

    const other = Math.max(
        0,
        report.total_sources - supporting - contradicting
    );

    const metrics = [

        ["Sources Analyzed", analyzed, "cyan"],

        ["Supporting", supporting, "green"],

        ["Contradicting", contradicting, "red"],

        ["Other / Unassessed", other, "amber"]

    ];


    metrics.forEach(([name, value, color]) => {

        const card = document.createElement("div");

        card.className = `verification-metric ${color}`;

        const number = document.createElement("h3");

        number.textContent = value;

        const caption = document.createElement("p");

        caption.textContent = name;

        card.append(number, caption);

        stats.appendChild(card);

    });


    panel.appendChild(stats);

    // WEIGHTED EVIDENCE DASHBOARD

    const weighted = report.weighted_analysis;

    if (weighted) {

        const weightedPanel =
            document.createElement("div");

        weightedPanel.className = "weighted-panel";

        const weightedTitle =
            document.createElement("h3");

        weightedTitle.textContent =
            "Weighted Evidence Analysis";

        weightedPanel.appendChild(weightedTitle);

        const support = weighted.support_score || 0;

        const contradiction =
            weighted.contradiction_score || 0;

        const total = support + contradiction;

        const metrics = [

            [
                "Supporting Weight",
                support,
                "weight-support"
            ],

            [
                "Contradicting Weight",
                contradiction,
                "weight-contradiction"
            ]

        ];

        metrics.forEach(([label, score, className]) => {

            const item = document.createElement("div");

            item.className = "weight-item";

            const heading = document.createElement("p");

            heading.textContent =
                `${label}: ${score.toFixed(2)}`;

            const track = document.createElement("div");

            track.className = "weight-track";

            const bar = document.createElement("div");

            bar.className = `weight-fill ${className}`;

            bar.style.width =
                `${total ? (score / total) * 100 : 0}%`;

            track.appendChild(bar);

            item.append(heading, track);

            weightedPanel.appendChild(item);

        });

        const publishers = document.createElement("p");

        publishers.className = "weighted-meta";

        publishers.textContent =
            `Supporting publishers: ${
                weighted.supporting_publishers
            } | Contradicting publishers: ${
                weighted.contradicting_publishers
            }`;

        weightedPanel.appendChild(publishers);

        if (weighted.conflicting_evidence) {

            const warning = document.createElement("p");

            warning.className = "conflict-warning";

            warning.textContent =
                "Conflicting evidence was detected. " +
                "The verdict uses minimum evidence requirements.";

            weightedPanel.appendChild(warning);

        }

        panel.appendChild(weightedPanel);

    }


    const note = document.createElement("p");

    note.className = "verification-note";

    note.textContent =
        "Preliminary assessment based on retrieved evidence. " +
        "Credibility weights and source grouping are heuristic estimates, not definitive proof.";

    panel.appendChild(note);

    renderIndependence(
        panel,
        report.weighted_analysis?.source_independence
    );
    renderOriginTracing(
        panel,
        report.origin_analysis
    );
    renderMutationAnalysis(
        panel,
        report.mutation_analysis
    );
    renderEvidenceGraph(
        panel,
        report
    );
    result.appendChild(panel);


}


// =================================
// SAVED INVESTIGATION REPORT VIEWER
// =================================

async function loadSavedReport() {

    const match = window.location.pathname.match(
        /^\/report\/(\d+)$/
    );

    if (!match) {
        return;
    }

    const investigationId = match[1];

    claimInput.readOnly = true;

    analyzeButton.disabled = true;

    analyzeButton.textContent =
        "Saved Investigation";

    analyzeButton.style.cursor = "default";

    result.textContent =
        "Loading saved investigation...";

    try {

        const response = await fetch(
            `/api/report/${investigationId}`
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Report unavailable."
            );

        }

        // DISPLAY SAVED CLAIM

        claimInput.value = data.claim;

        result.className = "result-success";

        result.replaceChildren();

        const heading =
            document.createElement("h3");

        heading.textContent =
            "Saved Investigation Report";

        const details =
            document.createElement("p");

        details.className = "result-details";

        details.textContent =
            `Investigation ID: ED-${String(
                data.investigation_id
            ).padStart(3, "0")}\n` +
            `Claim ID: ${data.claim_id}\n` +
            `Words: ${data.word_count}\n` +
            `Characters: ${data.character_count}\n` +
            `Status: ${data.status}\n` +
            `Saved at: ${
                new Date(data.saved_at).toLocaleString()
            }`;

        result.append(heading, details);
        if (data.report_saved) {

            renderPDFDownload(
                data.investigation_id
            );

        }


        // RESTORE AI ANALYSIS

        renderVerification(
            data.verification,
            data.verification_error
        );


        // RESTORE DISCOVERED SOURCES

        renderSources(
            data.sources || [],
            data.discovery_error,
            data.discovery_warnings || [],
            data.verification
        );


        // BACK TO HISTORY

        const backButton =
            document.createElement("a");

        backButton.className =
            "back-history-button";

        backButton.href = "/history";

        backButton.textContent =
            "← Back to Investigation History";

        result.prepend(backButton);

    } catch (error) {

        showError(error.message);

    }

}


loadSavedReport();

// =================================
// REANALYZE PREVIOUS INVESTIGATION
// =================================

function restorePreviousClaim() {

    if (window.location.pathname !== "/") {
        return;
    }

    const previousClaim =
        sessionStorage.getItem("reanalyze_claim");

    if (previousClaim) {

        claimInput.value = previousClaim;

        sessionStorage.removeItem(
            "reanalyze_claim"
        );

        investigation.scrollIntoView({
            behavior: "smooth"
        });

        claimInput.focus();

    }

}

restorePreviousClaim();

// =====================================
// SOURCE INDEPENDENCE DASHBOARD
// =====================================

function renderIndependence(parent, analysis) {

    if (!analysis) {
        return;
    }

    const panel = document.createElement("div");

    panel.className = "independence-panel";


    // PANEL HEADING

    const heading = document.createElement("h3");

    heading.textContent =
        "Source Independence Analysis";

    panel.appendChild(heading);


    const subtitle = document.createElement("p");

    subtitle.className = "independence-subtitle";

    subtitle.textContent =
        "Potential source dependency detection";

    panel.appendChild(subtitle);


    // STATISTICS

    const stats = document.createElement("div");

    stats.className = "independence-stats";


    const metrics = [

        ["Discovered Sources",
            analysis.total_sources],

        ["Evidence Groups",
            analysis.evidence_group_count],

        ["Grouped Source Reduction",
            analysis.grouped_source_reduction],

        ["Supporting Groups",
            analysis.supporting_groups],

        ["Contradicting Groups",
            analysis.contradicting_groups],

        ["Disputed Groups",
            (analysis.disputed_groups || []).length]

    ];


    metrics.forEach(([label, value]) => {

        const item = document.createElement("div");

        item.className = "independence-stat";

        const number = document.createElement("h4");

        number.textContent = value ?? 0;

        const caption = document.createElement("span");

        caption.textContent = label;

        item.append(number, caption);

        stats.appendChild(item);

    });

    panel.appendChild(stats);


    // SOURCE GROUP REDUCTION

    const reduction = analysis.total_sources > 0

        ? (
            analysis.grouped_source_reduction /
            analysis.total_sources
        ) * 100

        : 0;


    const reductionLabel = document.createElement("p");

    reductionLabel.className = "reduction-label";

    reductionLabel.textContent =
        `Source Group Reduction: ${reduction.toFixed(2)}%`;


    const track = document.createElement("div");

    track.className = "reduction-track";


    const fill = document.createElement("div");

    fill.className = "reduction-fill";

    fill.style.width = `${reduction}%`;

    track.appendChild(fill);

    panel.append(reductionLabel, track);


    // EVIDENCE GROUPS

    const groupHeading = document.createElement("h4");

    groupHeading.className = "group-heading";

    groupHeading.textContent =
        "Detected Evidence Groups";

    panel.appendChild(groupHeading);


    const groupList = document.createElement("div");

    groupList.className = "evidence-groups";


    (analysis.groups || []).forEach(group => {

        const card = document.createElement("div");

        card.className = "evidence-group-card";


        if (group.source_count > 1) {

            card.classList.add("multi-source-group");

        }


        const top = document.createElement("div");

        top.className = "group-top";


        const groupId = document.createElement("span");

        groupId.className = "group-id";

        groupId.textContent = group.group_id;


        const count = document.createElement("span");

        count.className = "group-count";

        count.textContent =
            `${group.source_count} source(s)`;


        top.append(groupId, count);


        const publishers = document.createElement("p");

        publishers.className = "group-publishers";

        publishers.textContent =
            (group.publishers || []).join(", ");


        const sourceList = document.createElement("div");

        sourceList.className = "group-source-list";


        (group.source_ids || []).forEach(id => {

            const sourceBadge =
                document.createElement("span");

            sourceBadge.className = "group-source-id";

            sourceBadge.textContent =
                `SRC-${String(id).padStart(2, "0")}`;

            sourceList.appendChild(sourceBadge);

        });


        card.append(top, publishers, sourceList);

        groupList.appendChild(card);

    });

    panel.appendChild(groupList);


    // CONTENT SIMILARITY MATCHES

    const pairs = analysis.similar_pairs || [];

    const pairHeading = document.createElement("h4");

    pairHeading.className = "group-heading";

    pairHeading.textContent =
        `Content Similarity Matches (${pairs.length})`;

    panel.appendChild(pairHeading);


    if (pairs.length === 0) {

        const message = document.createElement("p");

        message.className = "independence-subtitle";

        message.textContent =
            "No high-similarity content pairs detected.";

        panel.appendChild(message);

    }


    pairs.forEach(pair => {

        const match = document.createElement("div");

        match.className = "similarity-match";

        match.textContent =

            `Source ${pair.source_a} ↔ ` +

            `Source ${pair.source_b} — ` +

            `${(pair.similarity * 100).toFixed(1)}% similarity`;

        panel.appendChild(match);

    });


    // METHODOLOGY NOTE

    const note = document.createElement("p");

    note.className = "independence-note";

    note.textContent =

        "Groups are estimated using publisher identity " +

        "and retrieved text similarity. They do not prove " +

        "source independence or information origin.";


    panel.appendChild(note);

    parent.appendChild(panel);

}

// =====================================
// INFORMATION ORIGIN TRACING DASHBOARD
// =====================================

function renderOriginTracing(parent, analysis) {

    if (!analysis) {
        return;
    }


    function make(tag, className, text) {

        const element = document.createElement(tag);

        element.className = className;

        if (text !== undefined) {

            element.textContent = text;

        }

        return element;

    }


    const panel = make(
        "section",
        "origin-panel"
    );


    panel.append(

        make(
            "h3",
            "origin-heading",
            "Information Origin Tracing"
        ),

        make(
            "p",
            "origin-subtitle",
            "Temporal evidence and publication analysis"
        )

    );


    // EARLIEST SOURCE CANDIDATES

    const candidates = [

        [
            "Earliest Retrieved Source",

            analysis.earliest_retrieved_source
        ],

        [
            "Earliest Supporting Source",

            analysis.earliest_supporting_source
        ],

        [
            "Earliest Contradicting Source",

            analysis.earliest_contradicting_source
        ]

    ];


    candidates.forEach(([label, candidate]) => {

        const card = make(
            "div",
            "origin-candidate"
        );

        card.appendChild(

            make(
                "h4",
                "origin-candidate-label",
                label
            )

        );


        if (!candidate) {

            card.appendChild(

                make(
                    "p",
                    "origin-unavailable",
                    "No dated source available."
                )

            );

        } else {

            card.appendChild(

                make(
                    "h3",
                    "origin-date",
                    candidate.publication_date
                )

            );


            (candidate.sources || []).forEach(source => {

                card.append(

                    make(
                        "p",
                        "origin-source-title",
                        source.title
                    ),

                    make(
                        "p",
                        "origin-publisher",
                        `${source.publisher} · SRC-${
                            String(source.source_id)
                                .padStart(2, "0")
                        }`
                    )

                );

            });

            if (candidate.candidate_count > 1) {

                card.appendChild(

                    make(
                        "p",
                        "origin-subtitle",
                        `${candidate.candidate_count} sources share this earliest date.`
                    )

                );

            }

        }

        panel.appendChild(card);

    });


    // ORIGIN STATISTICS

    const stats = make(
        "div",
        "origin-stats"
    );


    const metrics = [

        ["Retrieved Sources",
            analysis.total_sources],

        ["Dated Sources",
            analysis.dated_sources],

        ["Unknown Dates",
            analysis.unknown_date_count],

        ["Invalid Dates",
            analysis.invalid_date_count],

        ["Dated Supporting",
            analysis.dated_supporting_sources],

        ["Dated Contradicting",
            analysis.dated_contradicting_sources]

    ];


    metrics.forEach(([label, value]) => {

        const item = make(
            "div",
            "origin-stat"
        );

        item.append(

            make(
                "h4",
                "origin-stat-value",
                value ?? 0
            ),

            make(
                "span",
                "origin-stat-label",
                label
            )

        );

        stats.appendChild(item);

    });

    panel.appendChild(stats);


    // PUBLICATION TIMELINE

    panel.appendChild(

        make(
            "h4",
            "timeline-heading",
            "Publication Timeline"
        )

    );


    const timeline = make(
        "div",
        "publication-timeline"
    );


    const entries = analysis.publication_timeline || [];


    if (entries.length === 0) {

        timeline.appendChild(

            make(
                "p",
                "origin-subtitle",
                "No usable publication dates found."
            )

        );

    }


    entries.forEach(entry => {

        const item = make(
            "div",
            "timeline-item"
        );


        const top = make(
            "div",
            "timeline-top"
        );


        const date = make(
            "span",
            "timeline-date",
            entry.publication_date
        );


        const status = make(
            "span",
            "timeline-status",
            entry.classification
        );

        status.dataset.status =
            entry.classification;


        top.append(date, status);


        const title = make(
            "h4",
            "timeline-title",
            entry.title
        );


        const publisher = make(
            "p",
            "timeline-publisher",
            entry.publisher
        );


        const gap = make(
            "span",
            "timeline-gap",
            entry.days_since_earliest === 0

                ? "Earliest retrieved date"

                : `+${entry.days_since_earliest} day(s) from earliest`
        );


        item.append(
            top,
            title,
            publisher,
            gap
        );

        timeline.appendChild(item);

    });

    panel.appendChild(timeline);


    // SOURCES WITHOUT VALID PUBLICATION DATES

    const undated = [

        ...(analysis.unknown_dates || []),

        ...(analysis.invalid_dates || [])

    ];


    if (undated.length > 0) {

        const details = make(
            "details",
            "origin-undated"
        );


        details.appendChild(

            make(
                "summary",
                "origin-undated-heading",
                `Sources without valid publication dates (${undated.length})`
            )

        );


        undated.forEach(source => {

            details.appendChild(

                make(
                    "p",
                    "origin-undated-source",
                    `${source.title} — ${source.date_status}`
                )

            );

        });

        panel.appendChild(details);

    }


    // METHODOLOGY AND LIMITATIONS

    panel.appendChild(

        make(

            "p",

            "origin-note",

            "This timeline uses reported publication metadata. " +

            "The earliest retrieved source is not necessarily " +

            "the original source. Publication dates have not " +

            "been independently verified. Information origin " +

            "remains unconfirmed."

        )

    );


    parent.appendChild(panel);

}

// =====================================
// MUTATION DETECTION DASHBOARD
// =====================================

function renderMutationAnalysis(parent, analysis) {

    if (!analysis) {
        return;
    }

    function make(tag, className, text) {

        const element = document.createElement(tag);

        element.className = className;

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;
    }

    const panel = make("section", "mutation-panel");

    panel.append(

        make(
            "h3",
            "mutation-heading",
            "Information Mutation Analysis"
        ),

        make(
            "p",
            "mutation-subtitle",
            "Evidence variation and discrepancy detection"
        )

    );


    // SUMMARY STATISTICS

    const stats = make("div", "mutation-stats");

    const metrics = [

        ["Comparisons", analysis.total_comparisons],

        ["Wording Variations", analysis.wording_variations],

        ["Exact Matches", analysis.exact_matches],

        ["Date Variations", analysis.date_variations],

        ["Numerical Variations", analysis.numerical_variations],

        ["Classification Conflicts", analysis.classification_conflicts]

    ];

    metrics.forEach(([label, value]) => {

        const item = make("div", "mutation-stat");

        item.append(

            make("h4", "mutation-value", value ?? 0),

            make("span", "mutation-label", label)

        );

        stats.appendChild(item);

    });

    panel.appendChild(stats);


    // REFERENCE EVIDENCE

    const reference = analysis.reference_source;

    if (reference) {

        const card = make("div", "mutation-reference");

        card.append(

            make(
                "h4",
                "mutation-group-title",
                `Reference Evidence — SRC-${
                    String(reference.source_id).padStart(2, "0")
                }`
            ),

            make(
                "p",
                "mutation-source",
                reference.title
            ),

            make(
                "p",
                "mutation-subtitle",
                reference.publisher
            ),

            make(
                "p",
                "mutation-subtitle",
                `Published: ${
                    reference.publication_date || "Unknown"
                }`
            ),

            make(
                "blockquote",
                "mutation-quote",
                reference.evidence_quote
            ),

            make(
                "p",
                "mutation-subtitle",
                analysis.reference_basis
            )

        );

        panel.appendChild(card);

    }


    // EVIDENCE COMPARISONS

    panel.appendChild(

        make(
            "h4",
            "mutation-group-title",
            "Evidence Comparisons"
        )

    );

    const comparisons = analysis.comparisons || [];

    if (comparisons.length === 0) {

        panel.appendChild(

            make(
                "p",
                "mutation-subtitle",
                "Not enough eligible evidence for comparison."
            )

        );

    }


    comparisons.forEach(comparison => {

        const card = make("details", "mutation-comparison");

        const types = comparison.variation_types || [];

        const summary = make(

            "summary",

            "mutation-summary",

            `SRC-${String(
                comparison.compared_source_id
            ).padStart(2, "0")} — ${types.join(" / ")}`

        );

        card.appendChild(summary);


        const content = make("div", "mutation-content");


        // REFERENCE QUOTE

        content.append(

            make(
                "h4",
                "mutation-quote-label",
                "Reference Evidence"
            ),

            make(
                "blockquote",
                "mutation-quote",
                comparison.reference_quote
            )

        );


        // COMPARED QUOTE

        content.append(

            make(
                "h4",
                "mutation-quote-label",
                "Compared Evidence"
            ),

            make(
                "blockquote",
                "mutation-quote compared-quote",
                comparison.compared_quote
            )

        );


        // WORDING SIMILARITY BAR

        const similarity = Math.max(

            0,

            Math.min(
                100,
                Number(comparison.wording_similarity || 0) * 100
            )

        );

        const track = make("div", "mutation-track");

        const fill = make("div", "mutation-fill");

        fill.style.width = `${similarity}%`;

        track.appendChild(fill);

        content.append(

            make(
                "p",
                "mutation-similarity",
                `Wording Similarity: ${similarity.toFixed(2)}%`
            ),

            track

        );


        // DATE COMPARISON

        const firstDates = comparison.reference_dates || [];

        const secondDates = comparison.compared_dates || [];

        let dateMessage;

        if (!firstDates.length || !secondDates.length) {

            dateMessage = "Insufficient detected date evidence.";

        } else if (comparison.date_difference) {

            dateMessage = "Potential date variation detected.";

        } else {

            dateMessage = "At least one detected date matches.";

        }

        content.append(

            make(
                "p",
                "mutation-date-info",
                `Reference event dates: ${
                    firstDates.join(", ") || "Not detected"
                }`
            ),

            make(
                "p",
                "mutation-date-info",
                `Compared event dates: ${
                    secondDates.join(", ") || "Not detected"
                }`
            ),

            make(
                "p",
                "mutation-date-info",
                dateMessage
            )

        );


        // NUMERICAL DIFFERENCES

        (comparison.numerical_differences || [])
            .forEach(difference => {

                content.appendChild(

                    make(

                        "p",

                        "mutation-warning",

                        `Potential numerical variation: ${
                            difference.reference_values.join(", ")
                        } vs ${
                            difference.compared_values.join(", ")
                        } ${difference.unit}`

                    )

                );

            });


        if (comparison.classification_conflict) {

            content.appendChild(

                make(
                    "p",
                    "mutation-warning",
                    "Conflicting evidence classifications detected."
                )

            );

        }


        content.appendChild(

            make(
                "p",
                "mutation-subtitle",
                comparison.chronology_available

                    ? "Publication chronology available."

                    : "Publication chronology incomplete."
            )

        );

        card.appendChild(content);

        panel.appendChild(card);

    });


    // METHODOLOGY NOTE

    panel.appendChild(

        make(

            "p",

            "mutation-note",

            "Wording similarity and detected discrepancies " +

            "are heuristic observations, not factual accuracy scores. " +

            "They do not establish copying, deliberate misinformation " +

            "or confirmed information mutation."

        )

    );

    parent.appendChild(panel);

}

// =====================================
// INTERACTIVE EVIDENCE GRAPH
// =====================================

function renderEvidenceGraph(parent, report) {

    const weighted = report?.weighted_analysis;

    const groups =
        weighted?.source_independence?.groups || [];

    if (!groups.length) {
        return;
    }

    const profiles = weighted.source_credibility || [];

    const assessments = report.source_analysis || [];

    const origin = report.origin_analysis || {};

    const sourceMetadata = [

        ...(origin.publication_timeline || []),

        ...(origin.unknown_dates || []),

        ...(origin.invalid_dates || [])

    ];


    // DOM HELPERS

    function make(tag, className, text) {

        const element = document.createElement(tag);

        element.className = className;

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;

    }


    function svgElement(tag, attributes = {}) {

        const element = document.createElementNS(

            "http://www.w3.org/2000/svg",

            tag

        );

        Object.entries(attributes).forEach(
            ([key, value]) => {

                element.setAttribute(key, value);

            }
        );

        return element;

    }


    function shorten(text, max = 22) {

        text = String(text || "");

        return text.length > max

            ? text.slice(0, max - 1) + "…"

            : text;

    }


    // GRAPH PANEL

    const panel = make("section", "graph-panel");

    panel.append(

        make(
            "h3",
            "graph-heading",
            "Interactive Evidence Graph"
        ),

        make(
            "p",
            "graph-subtitle",
            "Explore claim, evidence groups and sources."
        )

    );


    // GRAPH DIMENSIONS

    const columnWidth = 180;

    const largestGroup = Math.max(

        ...groups.map(
            group => group.source_ids.length
        )

    );

    const width = Math.max(

        360,

        groups.length * columnWidth + 40

    );

    const height = 230 + largestGroup * 65;

    const centre = width / 2;


    const viewport = make(
        "div",
        "graph-viewport"
    );


    const svg = svgElement("svg", {

        viewBox: `0 0 ${width} ${height}`,

        width: width,

        height: height,

        role: "group",

        "aria-label": "Interactive evidence network"

    });


    const edges = svgElement("g");

    const nodes = svgElement("g");

    svg.append(edges, nodes);

    viewport.appendChild(svg);


    // SOURCE DETAILS PANEL

    const details = make(

        "div",

        "graph-details"

    );

    details.setAttribute("aria-live", "polite");

    details.append(

        make(
            "h4",
            "graph-detail-heading",
            "Evidence Inspector"
        ),

        make(
            "p",
            "graph-subtitle",
            "Select a claim, group or source node."
        )

    );


    function showDetails(title, fields) {

        details.replaceChildren();

        details.appendChild(

            make(
                "h4",
                "graph-detail-heading",
                title
            )

        );

        fields.forEach(([label, value]) => {

            const row = make(
                "div",
                "graph-detail-row"
            );

            row.append(

                make(
                    "span",
                    "graph-detail-label",
                    label
                ),

                make(
                    "p",
                    "graph-detail-value",
                    String(value ?? "Unavailable")
                )

            );

            details.appendChild(row);

        });

    }


    // DRAW CONNECTION

    function drawEdge(path, className) {

        edges.appendChild(

            svgElement("path", {

                d: path,

                class: className,

                fill: "none"

            })

        );

    }


    // CREATE INTERACTIVE NODE

    function drawNode(

        x, y, w, h,

        title, subtitle,

        type, callback

    ) {

        const group = svgElement("g", {

            class: `graph-node ${type}`,

            tabindex: "0",

            role: "button",

            "aria-label": `${title}: ${subtitle}`,

            "aria-pressed": "false"

        });


        const rect = svgElement("rect", {

            x: x - w / 2,

            y: y,

            width: w,

            height: h,

            rx: 9

        });


        const first = svgElement("text", {

            x: x,

            y: y + 19,

            "text-anchor": "middle",

            class: "graph-node-title"

        });

        first.textContent = shorten(title);


        const second = svgElement("text", {

            x: x,

            y: y + 35,

            "text-anchor": "middle",

            class: "graph-node-subtitle"

        });

        second.textContent = shorten(subtitle);


        const tooltip = svgElement("title");

        tooltip.textContent = `${title} — ${subtitle}`;

        group.append(rect, first, second, tooltip);


        function selectNode() {

            svg.querySelectorAll(".graph-node")
                .forEach(node => {

                    node.classList.remove(
                        "graph-selected"
                    );

                    node.setAttribute(
                        "aria-pressed", "false"
                    );

                });

            group.classList.add("graph-selected");

            group.setAttribute(
                "aria-pressed", "true"
            );

            callback();

        }


        group.addEventListener(
            "click",
            selectNode
        );

        group.addEventListener("keydown", event => {

            if (
                event.key === "Enter" ||
                event.key === " "
            ) {

                event.preventDefault();

                selectNode();

            }

        });

        nodes.appendChild(group);

    }


    // CENTRAL CLAIM NODE

    const claimText = claimInput.value || "Claim";


    drawNode(

        centre, 20, 240, 50,

        "INVESTIGATED CLAIM",

        report.verdict || "Unassessed",

        "graph-claim",

        () => showDetails(

            "Investigated Claim",

            [

                ["Claim", claimText],

                ["Verdict", report.verdict],

                ["Analyzed Sources",
                    report.analyzed_sources],

                ["Evidence Groups", groups.length]

            ]

        )

    );


    // EVIDENCE GROUPS AND SOURCE NODES

    groups.forEach((group, index) => {

        const x =

            centre +

            (
                index - (groups.length - 1) / 2
            ) * columnWidth;


        const groupY = 120;


        drawEdge(

            `M ${centre} 70 ` +

            `V 95 H ${x} V ${groupY}`,

            "graph-group-edge"

        );


        drawNode(

            x, groupY, 150, 48,

            group.group_id,

            `${group.source_count} source(s)`,

            "graph-group",

            () => showDetails(

                `Evidence Group ${group.group_id}`,

                [

                    [
                        "Publishers",
                        group.publishers.join(", ")
                    ],

                    [
                        "Source Count",
                        group.source_count
                    ],

                    [
                        "Members",
                        group.source_ids.join(", ")
                    ],

                    [
                        "Relationship",
                        "Potential dependency grouping"
                    ]

                ]

            )

        );


        // DRAW EACH SOURCE

        group.source_ids.forEach((id, row) => {

            const profile = profiles.find(

                item => item.source_id === id

            ) || {};


            const assessment = assessments.find(

                item => item.source_id === id

            ) || {};


            const metadata = sourceMetadata.find(

                item => item.source_id === id

            ) || {};


            const classification =

                assessment.classification ||

                "Unassessed";


            const sourceY = 200 + row * 65;


            let type = "graph-other";


            if (classification === "Supporting") {

                type = "graph-supporting";

            } else if (
                classification === "Contradicting"
            ) {

                type = "graph-contradicting";

            }


            drawEdge(

                `M ${x - 60} ${groupY + 48} ` +

                `H ${x - 83} ` +

                `V ${sourceY + 23} ` +

                `H ${x - 64}`,

                "graph-source-edge"

            );


            drawNode(

                x, sourceY, 128, 46,

                `SRC-${String(id).padStart(2, "0")}`,

                classification,

                type,

                () => showDetails(

                    `Source ${id}`,

                    [

                        [
                            "Title",
                            metadata.title ||
                            "Title unavailable"
                        ],

                        [
                            "Publisher",
                            profile.publisher ||
                            metadata.publisher
                        ],

                        [
                            "Classification",
                            classification
                        ],

                        [
                            "Category",
                            profile.category
                        ],

                        [
                            "Assigned Weight",
                            profile.weight ?? "Unavailable"
                        ],

                        [
                            "Evidence Group",
                            group.group_id
                        ],

                        [
                            "Publication Date",
                            metadata.publication_date ||
                            "Unknown"
                        ],

                        [
                            "Evidence Quotation",
                            assessment.evidence_quote ||
                            "No validated quotation displayed"
                        ],

                        [
                            "AI Reasoning",
                            assessment.reason
                        ]

                    ]

                )

            );

        });

    });


    // GRAPH LEGEND

    const legend = make("div", "graph-legend");

    const legendItems = [

        ["Claim", "legend-claim"],

        ["Evidence Group", "legend-group"],

        ["Supporting", "legend-support"],

        ["Contradicting", "legend-contradiction"],

        ["Other", "legend-other"]

    ];

    legendItems.forEach(([label, type]) => {

        const item = make(
            "span",
            "graph-legend-item"
        );

        item.append(

            make(
                "span",
                `graph-dot ${type}`
            ),

            document.createTextNode(label)

        );

        legend.appendChild(item);

    });


    // METHODOLOGY NOTE

    const note = make(

        "p",

        "graph-note",

        "Connections represent investigation membership " +

        "and estimated source grouping. They do not prove " +

        "information transmission, copying or causal relationships."

    );


    panel.append(
        viewport,
        legend,
        details,
        note
    );

    parent.appendChild(panel);

}

// =====================================
// DOWNLOAD PDF REPORT BUTTON
// =====================================

function renderPDFDownload(investigationId) {

    const button = document.createElement("a");

    button.className = "pdf-download-button";

    button.href =
        `/api/report/${investigationId}/pdf`;

    button.textContent =
        "↓ Download Forensic PDF Report";

    result.prepend(button);

}

/* =====================================
   UNIVERSAL EVIDENCE CORRECTION BOX
===================================== */

window.renderEvidenceCorrection = function(container, report) {

    const correction =
        report?.correction?.primary_correction;

    if (!correction) {
        return;
    }

    function create(tag, className, text) {

        const element = document.createElement(tag);

        element.className = className;

        element.textContent = text;

        return element;
    }

    const box = create(
        "div",
        "evidence-correction-box",
        ""
    );

    box.appendChild(
        create(
            "h4",
            "evidence-correction-heading",
            "EVIDENCE-BACKED CORRECTION"
        )
    );

    box.appendChild(
        create(
            "p",
            "evidence-correction-text",
            correction.suggested_correction ||
            "Review the contradicting evidence below."
        )
    );

    box.appendChild(
        create(
            "div",
            "correction-evidence-label",
            "ORIGINAL EVIDENCE QUOTATION"
        )
    );

    box.appendChild(
        create(
            "blockquote",
            "correction-evidence-quote",
            correction.evidence_quote
        )
    );

    box.appendChild(
        create(
            "p",
            "correction-source-info",
            `Source: ${correction.publisher} | ${correction.category}`
        )
    );

    try {

        const url = new URL(correction.source_url);

        if (
            ["http:", "https:"].includes(url.protocol) &&
            !url.username &&
            !url.password
        ) {

            const link = create(
                "a",
                "correction-source-link",
                "View Evidence Source"
            );

            link.href = url.href;

            link.target = "_blank";

            link.rel = "noopener noreferrer";

            box.appendChild(link);
        }

    } catch (error) {
        // Ignore invalid source URLs.
    }

    box.appendChild(
        create(
            "p",
            "correction-disclaimer",
            "AI-suggested correction based on retrieved evidence. Not independently verified."
        )
    );

    container.appendChild(box);

};

