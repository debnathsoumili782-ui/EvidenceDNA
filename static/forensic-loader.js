
/* =====================================
   EVIDENCEDNA UNIVERSAL FORENSIC LOADER
===================================== */

window.EvidenceLoader = {

    create(mode = "single") {

        const configurations = {

            single: {
                title: "FORENSIC ANALYSIS IN PROGRESS",
                description:
                    "Discovering sources and evaluating evidence..."
            },

            extract: {
                title: "INTELLIGENT CLAIM EXTRACTION",
                description:
                    "Identifying independently verifiable factual statements..."
            },

            multi: {
                title: "MULTI-CLAIM FORENSIC ANALYSIS",
                description:
                    "Analyzing sources and verifying factual evidence..."
            }

        };

        const config =
            configurations[mode] || configurations.single;

        const loader = document.createElement("div");

        loader.className = "universal-forensic-loader";

        loader.setAttribute("role", "status");

        loader.innerHTML = `

            <div class="universal-scan-line"></div>

            <!-- FINGERPRINT RADAR -->

            <div class="universal-radar">

                <div class="radar-ring ring-one"></div>
                <div class="radar-ring ring-two"></div>
                <div class="radar-ring ring-three"></div>

                <div class="radar-sweep"></div>

                <svg class="radar-fingerprint"
                     viewBox="0 0 70 80"
                     aria-hidden="true">

                    <path d="M5 35C5 1 65 1 65 35"/>

                    <path d="M11 43V34C11 9 59 9 59 34V54"/>

                    <path d="M17 54V34C17 16 53 16 53 34V65"/>

                    <path d="M23 65C25 54 23 44 23 34C23 24 47 24 47 34V72"/>

                    <path d="M30 73C35 58 29 46 29 35C29 29 41 29 41 35V56C41 65 38 72 36 76"/>

                    <path d="M35 38V53"/>

                </svg>

            </div>


            <!-- DNA FORENSIC SCANNER -->

            <div class="paragraph-forensic-loader universal-dna-strip">

                <div class="forensic-dna">

                    <svg viewBox="0 0 48 72"
                         aria-hidden="true">

                        <path
                            class="dna-strand-one"
                            d="M8 3 C8 23 40 25 40 36
                               S8 51 8 69"
                        />

                        <path
                            class="dna-strand-two"
                            d="M40 3 C40 23 8 25 8 36
                               S40 51 40 69"
                        />

                        <g class="dna-connections">

                            <path d="M9 7H39"/>
                            <path d="M13 15H35"/>
                            <path d="M21 23H27"/>
                            <path d="M13 34H35"/>
                            <path d="M13 39H35"/>
                            <path d="M21 49H27"/>
                            <path d="M13 57H35"/>
                            <path d="M9 65H39"/>

                        </g>

                        <circle class="dna-core"
                                cx="24"
                                cy="36"
                                r="4"/>

                    </svg>

                </div>


                <div class="forensic-loader-content">

                    <div class="forensic-loader-title">

                        <span class="universal-loader-title"></span>

                        <span class="forensic-dots">
                            <i></i>
                            <i></i>
                            <i></i>
                        </span>

                    </div>

                    <p class="universal-loader-description"></p>

                    <div class="forensic-progress-track">

                        <div class="forensic-progress-bar"></div>

                    </div>

                </div>

            </div>


            <!-- LIVE STATUS -->

            <div class="universal-loader-status">

                <span class="universal-live-dot"></span>

                PROCESSING REQUEST

            </div>

        `;

        loader.querySelector(
            ".universal-loader-title"
        ).textContent = config.title;

        loader.querySelector(
            ".universal-loader-description"
        ).textContent = config.description;

        return loader;

    }

};
