
# EvidenceDNA

### AI-Powered Digital Information Forensics & Evidence Verification System

EvidenceDNA is a multilingual information verification and digital forensic analysis platform designed to investigate factual claims, evaluate retrieved evidence, identify information variations, and generate structured forensic reports.

Unlike conventional fact-checking tools, EvidenceDNA combines AI-assisted verification with source credibility assessment, evidence grouping, publication timeline analysis, and cryptographic fingerprinting.

---

## Live Demo

[Launch EvidenceDNA](https://evidencedna.onrender.com/)

Access: Password-protected portfolio demonstration.
Credentials are available upon request.

Hosted on Render's free tier. Cold starts may occur,
and investigation history is not permanently retained.

---

## Technology Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=for-the-badge)
![Tavily](https://img.shields.io/badge/Tavily-Search_API-0D9488?style=for-the-badge)

![Tests](https://img.shields.io/badge/Regression_Tests-33_Passed-success)
![Benchmark](https://img.shields.io/badge/Live_Benchmark-8%2F8_Passed-success)
![Language](https://img.shields.io/badge/Languages-English_%7C_Bengali-blue)

---

## Core Features

### AI-Assisted Claim Verification

- Real-time evidence discovery
- Gemini-powered evidence classification
- Exact evidence quotation validation
- Programmatic evidence admissibility checks
- Weighted verdict generation

### Multilingual Intelligence

- English and Bengali claim verification
- Bilingual source discovery
- Cross-language claim analysis
- Bengali and English date normalization

### Paragraph Investigation

- Automated factual claim extraction
- Verification of multiple individual claims
- Consolidated investigation dashboard
- Claim-level verdict distribution
- Evidence-backed suggested corrections

### Digital Information Forensics

- SHA-256 claim fingerprinting
- Retrieved article fingerprinting
- Source credibility assessment
- Publisher normalization
- Estimated evidence independence grouping
- Duplicate evidence reduction
- Publication timeline analysis
- Context-aware information variation detection
- Interactive evidence network visualization

### Investigation Management

- Persistent SQLite investigation history
- Saved individual forensic reports
- Consolidated paragraph reports
- Report retrieval and deletion
- Multilingual forensic PDF generation

### Security

- Request validation
- Public-mode access protection
- Rate limiting
- Security response headers
- Environment-based credential management

---

## System Architecture

```mermaid
flowchart TD
    A[User Input] --> B{Investigation Mode}
    B -->|Single Claim| D[Claim Processing]
    B -->|Paragraph| C[AI Claim Extraction]
    C --> D
    D --> E[Bilingual Source Discovery]
    E --> F[Tavily and Wikipedia]
    F --> G[Evidence Processing]
    G --> H[Gemini AI Verification]
    H --> I[Quotation Validation]
    I --> J[Evidence Admissibility Validation]
    J --> K[Source Credibility Engine]
    K --> L[Source Independence Analysis]
    L --> M[Weighted Verdict]
    M --> N[Origin Tracing]
    M --> O[Mutation Detection]
    M --> P[Suggested Correction]
    N --> Q[Forensic Report]
    O --> Q
    P --> Q
    Q --> R[(SQLite Storage)]
    R --> S[Investigation Dashboard]
    R --> T[PDF Report Generation]
```

---

## Verdict Classification

| Verdict | Description |
|---|---|
| Supported | Sufficient admissible evidence supports the claim |
| Contradicted | Sufficient admissible evidence contradicts the claim |
| Mixed Evidence | Sufficient evidence exists on opposing sides |
| Insufficient Evidence | Available evidence does not meet sufficiency requirements |

Verdicts are based on heuristic source weights,
validated quotations, and estimated evidence groups.

---

## Live Accuracy Benchmark

The following results were recorded during local
end-to-end API benchmark testing.

| Test Case | Actual Verdict | Result |
|---|---|---|
| The Sun is a star | Supported | PASS |
| Earth has two natural moons | Contradicted | PASS |
| India gained independence in 1947 | Supported | PASS |
| Tagore received the Nobel Prize in 1915 | Contradicted | PASS |
| Chandrayaan-3 landed in 2023 (Bengali) | Supported | PASS |
| India gained independence in 1950 (Bengali) | Contradicted | PASS |
| Tagore received the Nobel Prize in 1913 (Bengali) | Supported | PASS |
| Human settlement on Neptune in 1995 | Contradicted | PASS |

### Benchmark Summary

| Metric | Recorded Result |
|---|---:|
| Total benchmark cases | 8 |
| Successful cases | 8 |
| Failed cases | 0 |
| Execution errors | 0 |
| Benchmark pass rate | 100% |
| English cases passed | 5/5 |
| Bengali cases passed | 3/3 |
| Retrieved source references | 79 |
| Total execution time | 91.94 seconds |
| Average investigation time | 11.49 seconds |
| Automated regression tests passed | 33/33 |
| Registered source domains | 45 |

The Neptune test accepted either Contradicted
or Insufficient Evidence.

These results represent a limited benchmark dataset,
not a universal accuracy guarantee. Results may vary
with source availability and AI model behavior.

---

## Project Structure

```text
EvidenceDNA/
|
|-- core/
|   |-- ai_verification.py
|   |-- article_extraction.py
|   |-- claim_extraction.py
|   |-- correction_engine.py
|   |-- credibility_engine.py
|   |-- database.py
|   |-- evidence_validation.py
|   |-- multi_source.py
|   |-- mutation_detection.py
|   |-- origin_tracing.py
|   |-- paragraph_pdf.py
|   |-- paragraph_report.py
|   |-- paragraph_storage.py
|   |-- pdf_fonts.py
|   |-- pdf_report.py
|   |-- security.py
|   |-- source_discovery.py
|   |-- source_independence.py
|   `-- web_search.py
|
|-- static/
|   |-- fonts/
|   |-- logo.png
|   |-- CSS files
|   `-- JavaScript files
|
|-- templates/
|   |-- index.html
|   |-- history.html
|   |-- paragraph_history.html
|   `-- paragraph_report.html
|
|-- tests/
|-- benchmark_live.py
|-- main.py
|-- requirements.txt
|-- .env.example
|-- .gitignore
`-- README.md
```

---

## Installation and Local Setup

### 1. Clone the Repository

Clone this repository and open the EvidenceDNA
project directory.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` as
the configuration template.

Configure your Gemini and Tavily API credentials.

Never commit actual API keys or access passwords
to version control.

### 5. Start the Application

```bash
python main.py
```

Open the application at:

http://127.0.0.1:5000

---

## Running Tests

### Automated Regression Tests

```bash
python -m unittest discover -s tests -v
```

### Live API Benchmark

Start the application in one terminal:

```bash
python main.py
```

Run the benchmark in a second terminal:

```bash
python benchmark_live.py
```

Live benchmark execution requires configured API
credentials and consumes API credits.

---

## Forensic Methodology

EvidenceDNA follows a structured investigation
pipeline:

1. Claim identification
2. Evidence discovery
3. Retrieved text processing
4. AI-assisted evidence classification
5. Exact quotation validation
6. Evidence admissibility checking
7. Source credibility assessment
8. Estimated source independence analysis
9. Weighted verdict generation
10. Publication timeline and variation analysis
11. Suggested correction generation
12. Forensic report creation

---

## Limitations and Responsible Use

- AI classifications may contain errors.
- Retrieved sources may contain inaccurate information.
- Credibility weights are heuristic estimates.
- Exact quotation matching does not guarantee semantic correctness.
- Source grouping does not prove editorial independence.
- Publication metadata does not establish the original source of information.
- Detected variations do not prove deliberate misinformation.
- SHA-256 fingerprints identify stored content rather than authenticate external webpages.
- Suggested corrections are not independently verified.
- Bengali PDF text extraction may not perfectly preserve shaped Unicode characters.

EvidenceDNA is an experimental information
verification and forensic analysis tool, not a
substitute for independent fact-checking or
professional forensic investigation.

---

## Third-Party Services and Assets

- Google Gemini API
- Tavily Search API
- Wikipedia / MediaWiki API
- ReportLab
- Hind Siliguri
- Noto Sans Bengali

Bundled font licenses are included in their
respective directories.

---

## Developer

**Soumili Debnath**

B.Tech in Computer Science and Engineering

Areas of interest:

- Artificial Intelligence
- Digital Information Forensics
- Information Retrieval
- Multilingual NLP
- Web Application Development

---

<p align="center">
  <strong>EvidenceDNA</strong><br>
  Investigate Information. Examine Evidence. Trace Variations.
</p>
