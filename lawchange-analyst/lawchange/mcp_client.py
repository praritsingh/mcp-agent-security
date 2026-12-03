import os
from typing import Any
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

class LawChangeMCPClient:
    """MCP client used by the host Python application."""

    def __init__(self, server_url: str | None = None):
        self.server_url = server_url or os.getenv(
            "LAWCHANGE_MCP_URL", "http://127.0.0.1:8000/mcp"
        )

    async def list_tools(self) -> list[dict[str, Any]]:
        async with streamablehttp_client(self.server_url) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.list_tools()
                return [
                    {"name": t.name, "description": t.description, "input_schema": t.inputSchema}
                    for t in result.tools
                ]

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        async with streamablehttp_client(self.server_url) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool(name, arguments=arguments or {})
                if result.isError:
                    messages = [getattr(c, "text", str(c)) for c in result.content]
                    raise RuntimeError(f"MCP tool {name!r} failed: {'; '.join(messages)}")
                if result.structuredContent is not None:
                    return result.structuredContent
                output = []
                for item in result.content:
                    if getattr(item, "type", None) == "text":
                        output.append(item.text)
                return output
