from __future__ import annotations


def parse_lookup_value(value: str) -> int | str:
    """Convert a CLI lookup value to an integer when possible."""
    cleaned = value.strip()
    if cleaned.isdigit():
        return int(cleaned)
    return cleaned
