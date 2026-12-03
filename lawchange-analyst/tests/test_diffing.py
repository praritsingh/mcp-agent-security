import importlib

def test_compare_returns_text_diff(tmp_path, monkeypatch):
    monkeypatch.setenv("LAWCHANGE_DB_PATH", str(tmp_path / "test.db"))
    import lawchange.config as config
    import lawchange.storage as storage
    importlib.reload(config)
    importlib.reload(storage)

    old = storage.add_version(
        "Demo", "Section 1: old.", "https://example.invalid/demo",
        document_key="demo",
    )
    new = storage.add_version(
        "Demo", "Section 1: new.", "https://example.invalid/demo",
        document_key="demo",
    )
    result = storage.compare_versions(old["id"], new["id"])
    assert result["changed"] is True
    assert any("old." in line for line in result["diff"])
    assert any("new." in line for line in result["diff"])
