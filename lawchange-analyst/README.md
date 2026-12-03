# LawChange Analyst MCP

A Python starter project for storing legal document versions, comparing exact text changes, and optionally asking a local Ollama model to explain those changes. It includes an MCP server/client, a service layer, a CLI, and a Streamlit dashboard.

## Important limitations

- This is a technical research tool, not legal advice.
- The demo does not establish whether an Act or amendment is in force.
- Verify legal text and commencement details against official Indian sources, including India Code and the eGazette.
- This starter records official source URLs as provenance but does not automatically download URLs. Download official documents from the source and upload the PDF/TXT or paste extracted text.
- PDFs may contain scanned pages that need OCR; this starter extracts embedded text only.
- Keep the MCP server on localhost unless you add authentication and deployment security.

## Install

Requires Python 3.11+ and `uv`.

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

## Start the MCP server

Terminal 1:

```bash
python -m lawchange.server
```

Default endpoint: `http://127.0.0.1:8000/mcp`.

## Use the CLI

Terminal 2:

```bash
python -m lawchange.cli tools
python -m lawchange.cli add-text --title "Demo Act" --text "Section 1: A sample rule." --source-url "https://example.invalid/demo" --source-type sample
python -m lawchange.cli list
python -m lawchange.cli search --keyword sample
```

Copy the returned version IDs and compare them:

```bash
python -m lawchange.cli add-text --title "Demo Act" --document-key demo-act --text "Section 1: An updated sample rule." --source-url "https://example.invalid/demo" --source-type sample
python -m lawchange.cli compare --old 1 --new 2
python -m lawchange.cli analyze --old 1 --new 2
```

IDs are examples; use IDs returned by your commands.

## Dashboard

With the MCP server running:

```bash
streamlit run app.py
```

## Tests

```bash
pytest -q
```

## Official Indian legal sources

- India Code: https://www.indiacode.nic.in/indiacode/home.jsp
- eGazette: https://egazette.gov.in/

For official documents, download the source file from the official portal and upload the PDF/TXT through the dashboard or use the CLI to add extracted text. The source URL is stored as provenance metadata. Automatic website crawling is not included in this starter.

## Database

SQLite is created automatically at `data/lawchange.db` by default. Set `LAWCHANGE_DB_PATH` in `.env` to change it. Document versions are append-only in this application: a new upload creates a new version rather than overwriting an old one.
