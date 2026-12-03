from lawchange.storage import compare_versions

def compare(old_id: int, new_id: int) -> dict:
    return compare_versions(old_id, new_id)
