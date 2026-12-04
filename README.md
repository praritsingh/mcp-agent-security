# LawChange Analyst MCP
### Premium Legal-Tech Edition · Indian legal document versioning & comparison

![LawChange Analyst hero](assets/lawchange-hero.png)

**Track wording. Compare versions. Review changes with context.**

LawChange Analyst MCP is a Python starter project for storing legal-document versions, comparing exact text changes, and optionally asking a local Ollama model to explain those changes. This edition adds a premium navy-and-gold dashboard concept, a polished project README, and visual architecture assets.

> **Important:** This is a technical research tool, not legal advice. It does not determine whether an Act or amendment is in force. Verify legal text and commencement details against official Indian sources, including [India Code](https://www.indiacode.nic.in/indiacode/home.jsp) and the [eGazette](https://egazette.gov.in/).

## Highlights

| Capability | What it does |
|---|---|
| Version history | Keeps document versions append-only rather than overwriting earlier text |
| Exact comparison | Highlights inserted and deleted text between two versions |
| Optional AI explanation | Can use a local Ollama model to help explain changes; review outputs critically |
| MCP interface | Exposes project functionality through an MCP server/client workflow |
| CLI | Add text, list versions, search, compare, and analyze from the terminal |
| Dashboard | Browse, upload, and compare versions in a visual Streamlit interface |
| Provenance | Records official source URLs as metadata |

## Visual tour

![Architecture](assets/architecture.svg)

The dashboard uses a deep navy canvas, restrained gold highlights, editorial typography, and clear change states. It is designed for research workflows rather than legal conclusions.

## Quick start

Requirements: Python 3.11+ and `uv`.

```bash
uv venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

uv pip install -e ".[dev]"
cp .env.example .env
# Windows: copy .env.example .env
```

Start the MCP server:

```bash
python -m lawchange.server
```

Default endpoint: `http://127.0.0.1:8000/mcp`.

In another terminal, try the CLI:

```bash
python -m lawchange.cli tools
python -m lawchange.cli add-text --title "Demo Act" --text "Section 1: A sample rule." --source-url "https://example.invalid/demo" --source-type sample
python -m lawchange.cli list
python -m lawchange.cli search --keyword sample
```

Add another version using the same document key, then compare the IDs returned by your commands:

```bash
python -m lawchange.cli add-text --title "Demo Act" --document-key demo-act --text "Section 1: An updated sample rule." --source-url "https://example.invalid/demo" --source-type sample
python -m lawchange.cli compare --old 1 --new 2
python -m lawchange.cli analyze --old 1 --new 2
```

IDs above are illustrative. Use the actual IDs printed by your local database.

## Launch the redesigned dashboard

```bash
streamlit run app.py
```

The included `app.py` is a **standalone visual demo dashboard** with its own demo/session workflow so it can be previewed without assuming your existing service-layer schema. To connect it to your current MCP service, replace the clearly marked `DATA ADAPTER` functions in `app.py` with calls to your project's service layer or MCP client. Do not assume the dashboard demo store is the same database as `data/lawchange.db`.

### Upload notes

- Upload PDF or TXT files, or paste extracted text.
- PDF extraction uses embedded text only; scanned pages require OCR before upload.
- The dashboard records source URLs as provenance metadata; it does **not** crawl or download the URLs.
- Demo uploads are stored in the dashboard's local SQLite database at `data/lawchange_dashboard.db`. Keep this distinct from the core application's `data/lawchange.db` until you deliberately integrate the adapter.

## Official Indian legal sources

- [India Code](https://www.indiacode.nic.in/indiacode/home.jsp)
- [eGazette](https://egazette.gov.in/)

Download official documents from the portal and upload the file or extracted text. Confirm publication, commencement, amendments, and current status against official records.

## Configuration & database

The original starter creates `data/lawchange.db` automatically by default. Set `LAWCHANGE_DB_PATH` in `.env` to change it. Versions are append-only in the core application.

The redesigned dashboard demo uses `data/lawchange_dashboard.db`. This separation is intentional until a service adapter is configured.

## Tests

Run the starter project's tests:

```bash
pytest -q
```

If you add tests for the new dashboard adapter, cover malformed uploads, empty text, version ordering, and comparison output.

## Security & responsible use

- Keep the MCP server bound to localhost unless authentication and deployment security are added.
- Do not upload confidential or privileged documents to an untrusted environment.
- AI explanations are assistive summaries, not authoritative interpretations.
- Exact textual differences are not the same as legal effect.
- This project is a technical research tool, not legal advice.
