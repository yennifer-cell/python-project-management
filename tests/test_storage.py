from project_tracker.storage import JSONDataStore


def test_load_missing_file_returns_empty_payload(tmp_path) -> None:
    store = JSONDataStore(tmp_path / "missing.json")

    assert store.load() == {"users": [], "projects": [], "tasks": []}


def test_save_and_load_round_trip(tmp_path) -> None:
    path = tmp_path / "data.json"
    store = JSONDataStore(path)
    payload = {
        "users": [{"id": 1, "name": "Alex", "email": "alex@example.com", "project_ids": [1]}],
        "projects": [],
        "tasks": [],
    }

    store.save(payload)

    assert store.load() == payload
