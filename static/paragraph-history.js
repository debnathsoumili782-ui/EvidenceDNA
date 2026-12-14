
document.addEventListener("DOMContentLoaded", () => {

    const searchInput =
        document.getElementById("pb-search");

    const list =
        document.getElementById("pb-history-list");

    const message =
        document.getElementById("pb-history-message");

    if (!searchInput || !list || !message) return;


    // SEARCH PARAGRAPH REPORTS

    searchInput.addEventListener("input", () => {

        const query = searchInput.value
            .trim()
            .toLowerCase();

        const cards = list.querySelectorAll(
            ".pb-history-card"
        );

        let visible = 0;

        cards.forEach(card => {

            const matches = card.textContent
                .toLowerCase()
                .includes(query);

            card.hidden = !matches;

            if (matches) visible++;

        });

        message.textContent =

            visible === 0 && cards.length > 0

                ? "No matching paragraph reports."

                : "";

    });


    // DELETE PARAGRAPH REPORT

    list.addEventListener("click", async event => {

        const button = event.target.closest(
            ".pb-delete-btn"
        );

        if (!button || button.disabled) return;

        const reportId = Number(
            button.dataset.reportId
        );

        if (
            !Number.isInteger(reportId) ||
            reportId <= 0
        ) return;


        const confirmed = window.confirm(

            "Delete this consolidated paragraph report? " +

            "Individual investigations will remain unchanged."

        );

        if (!confirmed) return;

        button.disabled = true;

        button.textContent = "Deleting...";


        try {

            const response = await fetch(

                `/api/paragraph-reports/${reportId}`,

                {

                    method: "DELETE",

                    headers: {

                        "X-EvidenceDNA-Action":
                            "delete-paragraph-report"

                    }

                }

            );

            const data = await response.json();

            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "Unable to delete report."
                );

            }

            window.location.reload();

        } catch (error) {

            message.textContent = error.message;

            button.disabled = false;

            button.textContent = "Delete Report";

        }

    });

});
