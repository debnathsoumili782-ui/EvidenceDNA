
const historyList =
    document.getElementById("history-list");

const searchInput =
    document.getElementById("history-search");

const refreshButton =
    document.getElementById("refresh-history");

let records = [];
const verdictFilter =
    document.getElementById("verdict-filter");

// SAFE ELEMENT CREATION

function createElement(tag, className, text) {

    const element = document.createElement(tag);

    element.className = className;

    element.textContent = text;

    return element;
}


// LOAD DATABASE RECORDS

async function loadHistory() {

    refreshButton.disabled = true;

    refreshButton.classList.add("refreshing");

    try {

        const response = await fetch("/api/history");

        if (!response.ok) {

            throw new Error("Unable to load investigations.");

        }

        const data = await response.json();

        records = data.investigations;

        updateStatistics();

        renderHistory(searchInput.value);

    } catch (error) {

        historyList.replaceChildren(

            createElement(
                "p",
                "empty-history history-error",
                error.message
            )

        );

    } finally {

        refreshButton.disabled = false;

        refreshButton.classList.remove("refreshing");

    }
}


// UPDATE DASHBOARD STATISTICS

function updateStatistics() {

    const uniqueHashes = new Set(
        records.map(record => record.claim_hash)
    );

    const countStatus = status => {

        return records.filter(record =>

            String(record.status || "")
                .trim()
                .toLowerCase() === status.toLowerCase()

        ).length;

    };


    document.getElementById(
        "total-investigations"
    ).textContent = records.length;


    document.getElementById(
        "total-fingerprints"
    ).textContent = uniqueHashes.size;


    document.getElementById(
        "supported-investigations"
    ).textContent = countStatus("Supported");


    document.getElementById(
        "contradicted-investigations"
    ).textContent = countStatus("Contradicted");


    document.getElementById(
        "mixed-investigations"
    ).textContent = countStatus("Mixed Evidence");


    document.getElementById(
        "insufficient-investigations"
    ).textContent = countStatus("Insufficient Evidence");


    document.getElementById(
        "pending-investigations"
    ).textContent = countStatus(
        "Awaiting source investigation"
    );


    document.getElementById(
        "unavailable-investigations"
    ).textContent = countStatus(
        "Verification unavailable"
    );

}



// DISPLAY INVESTIGATIONS

function renderHistory(searchTerm = "") {

    historyList.replaceChildren();

    const query = searchTerm.trim().toLowerCase();

    const filtered = records.filter(record => {

        const selectedVerdict = verdictFilter.value;

        if (
            selectedVerdict !== "all" &&
            record.status !== selectedVerdict
        ) {
            return false;
        }


        const id =
            `ED-${String(record.id).padStart(3, "0")}`;

        return record.claim.toLowerCase().includes(query) ||

               record.claim_hash.toLowerCase().includes(query) ||

               id.toLowerCase().includes(query);

    });


    if (filtered.length === 0) {

        historyList.append(

            createElement(
                "p",
                "empty-history",
                "No investigations found."
            )

        );

        return;
    }


    filtered.forEach((record, index) => {

        const card = document.createElement("article");

        card.className = "history-card";

        card.style.animationDelay =
            `${Math.min(index * 0.05, 0.5)}s`;


        // RECORD ID AND STATUS

        const top = document.createElement("div");

        top.className = "record-top";


        const statusBadge = createElement(

            "span",
            "record-status",
            record.status

        );

        statusBadge.dataset.status = record.status;

        top.append(

            createElement(

                "span",
                "record-id",
                `ED-${String(record.id).padStart(3, "0")}`

            ),

            statusBadge

        );



        // CLAIM INFORMATION

        const claim = createElement(
            "p",
            "record-claim",
            record.claim
        );


        const date = new Date(
            record.created_at
        ).toLocaleString();


        const meta = createElement(
            "p",
            "record-meta",
            `${date} | ${record.word_count} words | ` +
            `${record.character_count} characters`
        );


        // EXPANDABLE DETAILS

        const details = document.createElement("details");

        details.className = "record-details";


        const summary = createElement(
            "summary",
            "",
            "View Digital Fingerprint"
        );


        const hash = createElement(
            "p",
            "record-hash",
            record.claim_hash
        );


        // COPY FINGERPRINT

        const copyButton = createElement(
            "button",
            "copy-button",
            "Copy Fingerprint"
        );


        copyButton.addEventListener("click", async () => {

            try {

                await navigator.clipboard.writeText(
                    record.claim_hash
                );

                copyButton.textContent = "Copied!";

            } catch (error) {

                copyButton.textContent = "Copy failed";

            }

            setTimeout(() => {

                copyButton.textContent = "Copy Fingerprint";

            }, 1500);

        });


        details.append(
            summary,
            hash,
            copyButton
        );


        card.append(
            top,
            claim,
            meta,
            details
        );

        // VIEW SAVED INVESTIGATION REPORT

        if (record.report_available) {

            const reportButton =
                document.createElement("a");

            reportButton.className =
                "view-report-button";

            reportButton.textContent =
                "View Full Report ↗";

            reportButton.href =
                `/report/${record.id}`;

            card.appendChild(reportButton);

            const pdfButton = document.createElement("a");

            pdfButton.className = "history-pdf-button";

            pdfButton.textContent = "↓ Download PDF";

            pdfButton.href =
                `/api/report/${record.id}/pdf`;

            card.appendChild(pdfButton);


        } else {

            const unavailable =
                document.createElement("p");

            unavailable.className =
                "report-unavailable";

            unavailable.textContent =
                "Complete report not available.";

            card.appendChild(unavailable);

        }

        // INVESTIGATION MANAGEMENT

        const actions =
            document.createElement("div");

        actions.className = "record-actions";


        // REANALYZE BUTTON

        const reanalyzeButton = createElement(

            "button",
            "reanalyze-button",
            "⟳ Reanalyze"

        );

        reanalyzeButton.addEventListener("click", () => {

            try {

                sessionStorage.setItem(
                    "reanalyze_claim",
                    record.claim
                );

                window.location.href = "/#investigate";

            } catch {

                alert("Unable to open investigation.");

            }

        });


        // DELETE BUTTON

        const deleteButton = createElement(

            "button",
            "delete-button",
            "Delete"

        );

        deleteButton.addEventListener("click", async () => {

            const confirmed = confirm(

                `Delete ED-${String(record.id)
                    .padStart(3, "0")}? \n\n` +

                "This will permanently delete " +
                "the investigation and its saved report."

            );

            if (!confirmed) {
                return;
            }

            deleteButton.disabled = true;

            deleteButton.textContent = "Deleting...";

            try {

                const response = await fetch(

                    `/api/history/${record.id}`,

                    {
                        method: "DELETE",

                        headers: {
                            "X-EvidenceDNA-Action":
                                "delete-investigation"
                        }
                    }

                );

                const data = await response.json();

                if (!response.ok) {

                    throw new Error(
                        data.error || "Deletion failed."
                    );

                }

                await loadHistory();

            } catch (error) {

                alert(error.message);

            } finally {

                deleteButton.disabled = false;

                deleteButton.textContent = "Delete";

            }

        });


        actions.append(

            reanalyzeButton,
            deleteButton

        );

        card.appendChild(actions);

        historyList.append(card);

    });

}


// LIVE SEARCH

searchInput.addEventListener("input", () => {

    renderHistory(searchInput.value);

});


// REFRESH BUTTON

refreshButton.addEventListener("click", loadHistory);


// INITIAL PAGE LOAD

loadHistory();

verdictFilter.addEventListener("change", () => {

    renderHistory(searchInput.value);

});