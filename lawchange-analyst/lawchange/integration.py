from typing import Any
from lawchange.mcp_client import LawChangeMCPClient

class LawChangeService:
    """Stable application-facing wrapper around the MCP client."""

    def __init__(self, client: LawChangeMCPClient | None = None):
        self.client = client or LawChangeMCPClient()

    async def available_features(self) -> list[dict[str, Any]]:
        return await self.client.list_tools()

    async def add_document_version(
        self, title: str, content: str, source_url: str,
        source_type: str = "uploaded", document_key: str = "",
        jurisdiction: str = "India",
    ) -> Any:
        if not title.strip() or not content.strip() or not source_url.strip():
            raise ValueError("Title, content, and source URL are required.")
        return await self.client.call_tool("add_document_version", {
            "title": title, "content": content, "source_url": source_url,
            "source_type": source_type, "document_key": document_key,
            "jurisdiction": jurisdiction,
        })

    async def list_documents(self, limit: int = 100) -> Any:
        return await self.client.call_tool("list_documents", {"limit": limit})

    async def search_documents(self, keyword: str) -> Any:
        if not keyword.strip():
            raise ValueError("Search keyword cannot be empty.")
        return await self.client.call_tool("search_laws", {"keyword": keyword})

    async def compare_versions(self, old_id: int, new_id: int) -> Any:
        if old_id <= 0 or new_id <= 0:
            raise ValueError("Version IDs must be positive integers.")
        if old_id == new_id:
            raise ValueError("Choose two different version IDs.")
        return await self.client.call_tool("compare_law_versions", {
            "old_version_id": old_id, "new_version_id": new_id,
        })

    async def analyze_changes(self, old_id: int, new_id: int) -> Any:
        if old_id <= 0 or new_id <= 0:
            raise ValueError("Version IDs must be positive integers.")
        if old_id == new_id:
            raise ValueError("Choose two different version IDs.")
        return await self.client.call_tool("analyze_legal_impact", {
            "old_version_id": old_id, "new_version_id": new_id,
        })
