# -*- coding: utf-8 -*-
"""
Milestone 3 — Data Collection Helper
=====================================
Run this script to scaffold your labeled CSV.

It does NOT scrape Reddit automatically — you manually paste posts in.
This keeps the process credential-free and lets you make labeling decisions
as you go rather than labeling a dump after the fact.

Usage:
    python collect_data.py

Controls:
    Type or paste the post text, press Enter twice to submit.
    Then type the label (analysis / hot_take / reaction).
    Optionally add a short note about the labeling decision.
    Type 'quit' at the text prompt to stop and save.
"""

import csv
import os
import sys
from pathlib import Path

LABEL_MAP = {
    "analysis": 0,
    "hot_take": 1,
    "reaction": 2,
}

OUTPUT_CSV = Path("labeled_data.csv")
FIELDNAMES = ["text", "label", "notes"]


def load_existing(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_all(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def get_multiline_input(prompt: str) -> str:
    """Read until the user enters a blank line."""
    print(prompt)
    lines = []
    while True:
        line = input()
        if line == "":
            if lines:
                break
            continue
        if line.strip().lower() == "quit":
            return "quit"
        lines.append(line)
    return " ".join(lines).strip()


def get_label() -> str:
    valid = list(LABEL_MAP.keys())
    while True:
        raw = input(f"Label ({' / '.join(valid)}): ").strip().lower()
        if raw in valid:
            return raw
        print(f"  Invalid. Choose from: {', '.join(valid)}")


def label_distribution(rows: list[dict]) -> str:
    counts = {k: 0 for k in LABEL_MAP}
    for r in rows:
        if r["label"] in counts:
            counts[r["label"]] += 1
    total = len(rows)
    parts = [f"{k}: {v} ({v/total*100:.0f}%)" for k, v in counts.items()] if total else []
    return f"Total: {total}  |  " + "  ".join(parts)


def main() -> None:
    rows = load_existing(OUTPUT_CSV)
    print(f"\n=== TakeMeter Data Collector ===")
    print(f"Saving to: {OUTPUT_CSV.resolve()}")
    print(f"Current status — {label_distribution(rows)}")
    print("\nPaste a post, press Enter on a blank line to submit. Type 'quit' to exit.\n")

    while True:
        text = get_multiline_input("Post text (blank line to submit):")
        if text == "quit":
            break

        if not text:
            continue

        label = get_label()
        notes = input("Notes (optional, press Enter to skip): ").strip()

        rows.append({"text": text, "label": label, "notes": notes})
        save_all(OUTPUT_CSV, rows)

        print(f"\n  ✓ Saved. {label_distribution(rows)}\n")

    print(f"\nDone. {len(rows)} examples saved to {OUTPUT_CSV}")
    print("Next: upload labeled_data.csv to Colab (Section 1 of the notebook).\n")

    # Final distribution check
    counts = {k: 0 for k in LABEL_MAP}
    for r in rows:
        if r["label"] in counts:
            counts[r["label"]] += 1
    min_count = min(counts.values()) if counts else 0
    if len(rows) < 200:
        print(f"⚠  You have {len(rows)} examples — target is 200+.")
    if min_count < 30:
        print(f"⚠  Smallest class has {min_count} examples — aim for 30+ per class.")
    if len(rows) >= 200 and min_count >= 30:
        print("✅ Dataset looks good — proceed to Milestone 4.")


if __name__ == "__main__":
    main()
