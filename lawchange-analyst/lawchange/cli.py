import argparse
import asyncio
import json
from pathlib import Path
from pypdf import PdfReader

from lawchange.integration import LawChangeService

def read_file(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        reader = PdfReader(str(p))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return p.read_text(encoding="utf-8")

async def run(args):
    service = LawChangeService()
    if args.command == "tools":
        result = await service.available_features()
    elif args.command == "list":
        result = await service.list_documents(args.limit)
    elif args.command == "search":
        result = await service.search_documents(args.keyword)
    elif args.command == "add-text":
        result = await service.add_document_version(
            args.title, args.text, args.source_url, args.source_type,
            args.document_key, args.jurisdiction,
        )
    elif args.command == "add-file":
        text = read_file(args.path)
        result = await service.add_document_version(
            args.title, text, args.source_url, args.source_type,
            args.document_key, args.jurisdiction,
        )
    elif args.command == "compare":
        result = await service.compare_versions(args.old, args.new)
    elif args.command == "analyze":
        result = await service.analyze_changes(args.old, args.new)
    else:
        raise ValueError("Unknown command")
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))

def main():
    parser = argparse.ArgumentParser(description="LawChange Analyst MCP client CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("tools")
    list_p = sub.add_parser("list")
    list_p.add_argument("--limit", type=int, default=100)
    search = sub.add_parser("search")
    search.add_argument("--keyword", required=True)
    add = sub.add_parser("add-text")
    add.add_argument("--title", required=True)
    add.add_argument("--text", required=True)
    add.add_argument("--source-url", required=True)
    add.add_argument("--source-type", default="uploaded")
    add.add_argument("--document-key", default="")
    add.add_argument("--jurisdiction", default="India")
    file_p = sub.add_parser("add-file")
    file_p.add_argument("--title", required=True)
    file_p.add_argument("--path", required=True)
    file_p.add_argument("--source-url", required=True)
    file_p.add_argument("--source-type", default="uploaded")
    file_p.add_argument("--document-key", default="")
    file_p.add_argument("--jurisdiction", default="India")
    compare = sub.add_parser("compare")
    compare.add_argument("--old", type=int, required=True)
    compare.add_argument("--new", type=int, required=True)
    analyze = sub.add_parser("analyze")
    analyze.add_argument("--old", type=int, required=True)
    analyze.add_argument("--new", type=int, required=True)
    args = parser.parse_args()
    asyncio.run(run(args))

if __name__ == "__main__":
    main()
