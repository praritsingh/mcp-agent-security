
import asyncio
from google import genai

from lawchange.config import GEMINI_API_KEY, GEMINI_MODEL
from lawchange.storage import compare_versions, get_version


async def analyze_changes_async(
    old_id: int,
    new_id: int,
) -> dict:
    # Compare the stored document text.
    comparison = compare_versions(old_id, new_id)
    old = get_version(old_id)
    new = get_version(new_id)

    if old is None or new is None:
        raise ValueError("One or both version IDs were not found.")

    if not comparison["changed"]:
        return {
            "analysis": (
                "No textual differences were found between these versions. "
                "There is no text change to analyze."
            ),
            "model": GEMINI_MODEL,
            "old_source": old["source_url"],
            "new_source": new["source_url"],
            "old_version_id": old_id,
            "new_version_id": new_id,
            "automated_analysis": False,
            "disclaimer": (
                "Automated research support, not legal advice. "
                "Verify against official sources."
            ),
        }

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add it to your .env file."
        )

    prompt = f"""
You assist with legal-document research in India.

Analyze ONLY the textual differences provided below.

Rules:
- Do not claim a law is in force, repealed, commenced, or applicable
  unless the supplied evidence establishes that fact.
- Distinguish:
  1. Directly observed text changes.
  2. Possible practical implications, clearly labelled as possibilities.
  3. Questions requiring verification by a qualified legal professional.
- Do not provide definitive legal advice.
- Mention both source URLs and version IDs.
- If the text is fictional, incomplete, or insufficient, say so.
- Do not invent legal authorities, citations, or facts.

OLD SOURCE: {old['source_url']}
OLD VERSION ID: {old_id}
OLD SHA-256: {old['sha256']}

NEW SOURCE: {new['source_url']}
NEW VERSION ID: {new_id}
NEW SHA-256: {new['sha256']}

UNIFIED TEXT DIFF:
{chr(10).join(comparison['diff'])[:18000]}
"""

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = await client.aio.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )

        analysis_text = response.text or (
            "Gemini returned an empty response. Please try again."
        )

        return {
            "analysis": analysis_text,
            "model": GEMINI_MODEL,
            "old_source": old["source_url"],
            "new_source": new["source_url"],
            "old_version_id": old_id,
            "new_version_id": new_id,
            "automated_analysis": True,
            "disclaimer": (
                "Automated research support, not legal advice. "
                "Verify against official sources."
            ),
        }

    except Exception as exc:
        raise RuntimeError(
            f"Gemini analysis failed ({type(exc).__name__}): {exc}"
        ) from exc


def analyze_changes(old_id: int, new_id: int) -> dict:
    """Synchronous wrapper for existing callers."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(analyze_changes_async(old_id, new_id))

    raise RuntimeError(
        "An event loop is already running. "
        "Use 'await analyze_changes_async(old_id, new_id)' instead."
    )
