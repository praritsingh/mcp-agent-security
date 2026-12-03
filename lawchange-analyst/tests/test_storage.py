import hashlib
import importlib
from pathlib import Path

def test_storage_versioning_and_provenance(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    monkeypatch.setenv("LAWCHANGE_DB_PATH", str(db))
    import lawchange.config as config
    import lawchange.storage as storage
    importlib.reload(config)
    importlib.reload(storage)

    one = storage.add_version(
        title="Demo Act", content="Section 1: Old text.",
        source_url="https://example.invalid/demo", source_type="sample",
        document_key="demo-act",
    )
    two = storage.add_version(
        title="Demo Act", content="Section 1: New text.",
        source_url="https://example.invalid/demo", source_type="sample",
        document_key="demo-act",
    )
    assert one["version_number"] == 1
    assert two["version_number"] == 2
    saved = storage.get_version(two["id"])
    assert saved["sha256"] == hashlib.sha256(
        b"Section 1: New text."
    ).hexdigest()
    assert len(storage.list_versions()) == 2
