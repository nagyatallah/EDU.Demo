#!/usr/bin/env python3
"""Apply reviewed spreadsheet translations to the existing inline page dictionary.

Usage:
  python3 tools/sync_translations.py content/translations.csv index.html
  python3 tools/sync_translations.py --check content/translations.csv index.html

Only keys present in the CSV are changed. All other page content and component
markup remains untouched. Standard-library only; no dependencies to install.
"""

import argparse
import csv
import json
import os
import re
import sys
import tempfile
from pathlib import Path

LOCALES = ("en", "ar", "tr")
REQUIRED_COLUMNS = ("key", *LOCALES)
START_MARKER = "var translations = {"
END_MARKER = "function applyLang(lang)"
KEY_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def load_rows(csv_path: Path):
    rows = []
    seen = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or any(column not in reader.fieldnames for column in REQUIRED_COLUMNS):
            raise ValueError("CSV must include these headers: " + ",".join(REQUIRED_COLUMNS))

        for line_number, row in enumerate(reader, start=2):
            key = (row.get("key") or "").strip()
            if not key:
                continue
            if not KEY_PATTERN.fullmatch(key):
                raise ValueError(f"Invalid translation key on CSV line {line_number}: {key!r}")
            if key in seen:
                raise ValueError(f"Duplicate translation key on CSV line {line_number}: {key}")
            seen.add(key)

            values = {}
            for locale in LOCALES:
                value = row.get(locale)
                if value is None or not value.strip():
                    raise ValueError(f"Missing {locale} translation for {key} on CSV line {line_number}")
                if any(ord(char) < 32 and char not in "\t\n\r" for char in value):
                    raise ValueError(f"Control character in {locale} translation for {key}")
                values[locale] = value
            rows.append((key, values))

    if not rows:
        raise ValueError("CSV contains no translation rows")
    return rows


def update_source(source: str, rows):
    start = source.find(START_MARKER)
    end = source.find(END_MARKER, start + len(START_MARKER))
    if start < 0 or end < 0:
        raise ValueError("Could not find the translations dictionary in index.html; no changes made")

    dictionary = source[start:end]
    locale_matches = {
        locale: re.search(r"(?m)^\s*" + locale + r":\s*\{", dictionary)
        for locale in LOCALES
    }
    if any(match is None for match in locale_matches.values()):
        raise ValueError("Could not locate all en/ar/tr translation sections; no changes made")

    positions = {locale: match.start() for locale, match in locale_matches.items()}
    ordered = sorted((position, locale) for locale, position in positions.items())
    locale_ranges = {}
    for index, (position, locale) in enumerate(ordered):
        next_position = ordered[index + 1][0] if index + 1 < len(ordered) else len(dictionary)
        locale_ranges[locale] = (position, next_position)

    for key, values in rows:
        for locale in LOCALES:
            section_start, section_end = locale_ranges[locale]
            section = dictionary[section_start:section_end]
            pattern = re.compile(r"(?m)^(\s*" + re.escape(key) + r":\s*)\"(?:\\.|[^\"\\])*\"")
            replacement = lambda match, value=values[locale]: match.group(1) + json.dumps(value, ensure_ascii=False)
            updated, count = pattern.subn(replacement, section)
            if count != 1:
                raise ValueError(f"Expected exactly one {locale}.{key} entry in index.html, found {count}; no changes made")
            dictionary = dictionary[:section_start] + updated + dictionary[section_end:]
            delta = len(updated) - len(section)
            # Keep all later locale spans aligned after a changed string length.
            if delta:
                for later_locale, (later_start, later_end) in locale_ranges.items():
                    if later_start >= section_end:
                        locale_ranges[later_locale] = (later_start + delta, later_end + delta)

    return source[:start] + dictionary + source[end:]


def write_atomically(path: Path, content: str):
    descriptor, temporary_name = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate and report without writing")
    parser.add_argument("csv_file", type=Path, help="reviewed CSV exported from the spreadsheet")
    parser.add_argument("html_file", type=Path, help="page file to update (normally index.html)")
    args = parser.parse_args()

    rows = load_rows(args.csv_file)
    original = args.html_file.read_text(encoding="utf-8")
    updated = update_source(original, rows)
    if args.check:
        print(f"Validated {len(rows)} translation rows; no files changed.")
        return 0
    if updated == original:
        print("Translations are already up to date; no files changed.")
        return 0
    write_atomically(args.html_file, updated)
    print(f"Updated {len(rows)} translation keys in {args.html_file}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, csv.Error) as error:
        print(f"Translation sync failed: {error}", file=sys.stderr)
        raise SystemExit(1)
