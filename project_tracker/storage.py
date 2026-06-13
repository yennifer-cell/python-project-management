from __future__ import annotations

import json
from pathlib import Path


class JSONDataStore:
    """Persist tracker data in a JSON file."""

    def __init__(self, file_path: str | Path) -> None:
        """Create a JSON store rooted at the provided file path."""
        self.file_path = Path(file_path)

    def empty_payload(self) -> dict:
        """Return an empty data payload."""
        return {"users": [], "projects": [], "tasks": []}

    def load(self) -> dict:
        """Load data from disk or return an empty payload when missing."""
        if not self.file_path.exists():
            return self.empty_payload()
        try:
            with self.file_path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Malformed JSON in {self.file_path}") from exc
        if not isinstance(payload, dict):
            raise ValueError(f"Unexpected data format in {self.file_path}")
        return {
            "users": payload.get("users", []),
            "projects": payload.get("projects", []),
            "tasks": payload.get("tasks", []),
        }

    def save(self, payload: dict) -> None:
        """Write the current data payload to disk."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with self.file_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
