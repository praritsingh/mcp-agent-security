from mcp.server.fastmcp import FastMCP

from lawchange.storage import add_version, list_versions, search_documents, compare_versions
from lawchange.analysis import analyze_changes

mcp = FastMCP("LawChange Analyst MCP", host="127.0.0.1", port=8000)

@mcp.tool()
def add_document_version(
    title: str,
    content: str,
    source_url: str,
    source_type: str = "uploaded",
    document_key: str = "",
    jurisdiction: str = "India",
) -> dict:
    """Store a new immutable version of a legal document with provenance metadata."""
    return add_version(
        title=title,
        content=content,
        source_url=source_url,
        source_type=source_type,
        document_key=document_key or None,
        jurisdiction=jurisdiction,
    )

@mcp.tool()
def list_documents(limit: int = 100) -> list[dict]:
    """List stored legal document versions and provenance metadata."""
    return list_versions(limit)

@mcp.tool()
def search_laws(keyword: str, limit: int = 50) -> list[dict]:
    """Search stored legal document titles and extracted text."""
    return search_documents(keyword, limit)

@mcp.tool()
def compare_law_versions(old_version_id: int, new_version_id: int) -> dict:
    """Compare two stored versions and return a line-level unified diff and source metadata."""
    return compare_versions(old_version_id, new_version_id)

@mcp.tool()
def analyze_legal_impact(old_version_id: int, new_version_id: int) -> dict:
    """Ask a configured local Ollama model to explain textual changes; not legal advice."""
    return analyze_changes(old_version_id, new_version_id)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
