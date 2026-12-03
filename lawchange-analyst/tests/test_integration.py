import pytest
from lawchange.integration import LawChangeService

@pytest.mark.asyncio
async def test_search_rejects_empty_keyword():
    service = LawChangeService()
    with pytest.raises(ValueError):
        await service.search_documents(" ")

@pytest.mark.asyncio
async def test_compare_rejects_same_version():
    service = LawChangeService()
    with pytest.raises(ValueError):
        await service.compare_versions(3, 3)

@pytest.mark.asyncio
async def test_compare_rejects_nonpositive_ids():
    service = LawChangeService()
    with pytest.raises(ValueError):
        await service.compare_versions(0, 2)
