from __future__ import annotations


def normalize_spaces(text: str) -> str:
    return " ".join(text.split())


def remove_repeated_tail(text: str) -> str:
    text = text.strip()
    if not text:
        return text

    parts = text.split()
    if len(parts) >= 6 and parts[-3:] == parts[-6:-3]:
        return " ".join(parts[:-3])
    return text
