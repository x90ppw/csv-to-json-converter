#!/usr/bin/env python3
"""csv2json — convert CSV to JSON from the command line.

Zero dependencies, standard library only. Reads a CSV file (or stdin) and
writes a JSON array of objects (or stdout). The delimiter is auto-detected
(comma, semicolon, tab or pipe), numbers and booleans are typed
automatically, and duplicate or missing header names are handled safely.

Usage:
    python3 csv2json.py data.csv                 # prints JSON to stdout
    python3 csv2json.py data.csv -o data.json    # writes a file
    cat data.csv | python3 csv2json.py            # reads from stdin
    python3 csv2json.py data.csv --compact       # minified JSON
    python3 csv2json.py data.csv --no-header     # rows become arrays
    python3 csv2json.py data.csv --delimiter ';' # force a delimiter
"""

import argparse
import csv
import json
import sys
from io import StringIO

DELIMITERS = [",", ";", "\t", "|"]


def sniff_delimiter(sample: str, forced: str | None) -> str:
    """Pick the delimiter: explicit flag wins, otherwise sniff the sample."""
    if forced:
        return forced
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters="".join(DELIMITERS))
        return dialect.delimiter
    except csv.Error:
        return ","


def coerce(value: str):
    """Turn a cell string into int, float, bool or None when it looks like one."""
    text = value.strip()
    if text == "":
        return None
    lowered = text.lower()
    if lowered in ("true", "yes"):
        return True
    if lowered in ("false", "no"):
        return False
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        pass
    return value


def unique_headers(headers: list[str]) -> list[str]:
    """Deduplicate headers (name, name_2, name_3, ...) and fill blanks."""
    seen: dict[str, int] = {}
    out: list[str] = []
    for i, raw in enumerate(headers):
        name = (raw or "").strip() or f"column_{i + 1}"
        if name in seen:
            seen[name] += 1
            name = f"{name}_{seen[name]}"
        else:
            seen[name] = 1
        out.append(name)
    return out


def convert(text: str, delimiter: str | None, no_header: bool) -> list:
    """Parse CSV text into a JSON-serialisable list."""
    reader = csv.reader(StringIO(text), delimiter=sniff_delimiter(text[:4096], delimiter))
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        return []
    if no_header:
        return [[coerce(cell) for cell in row] for row in rows]
    headers = unique_headers(rows[0])
    result = []
    for row in rows[1:]:
        padded = row + [""] * (len(headers) - len(row))
        result.append({h: coerce(c) for h, c in zip(headers, padded)})
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="csv2json",
        description="Convert CSV to JSON. Reads a file or stdin, writes a file or stdout.",
    )
    parser.add_argument("input", nargs="?", help="CSV file to read (omit to read stdin)")
    parser.add_argument("-o", "--output", help="JSON file to write (default: stdout)")
    parser.add_argument("-d", "--delimiter", choices=DELIMITERS,
                        help="force a delimiter instead of auto-detecting it")
    parser.add_argument("--no-header", action="store_true",
                        help="treat the first row as data, emit arrays instead of objects")
    parser.add_argument("--compact", action="store_true",
                        help="emit minified JSON instead of indented JSON")
    parser.add_argument("--no-coerce", action="store_true",
                        help="keep every cell as a string")
    args = parser.parse_args(argv)

    try:
        if args.input:
            with open(args.input, newline="", encoding="utf-8-sig") as f:
                text = f.read()
        else:
            text = sys.stdin.read()
    except OSError as exc:
        print(f"csv2json: cannot read input: {exc}", file=sys.stderr)
        return 1

    data = convert(text, args.delimiter, args.no_header)
    if args.no_coerce:
        data = json.loads(json.dumps(data), parse_int=str, parse_float=str)

    dump_kwargs = {"ensure_ascii": False}
    if args.compact:
        dump_kwargs["separators"] = (",", ":")
    else:
        dump_kwargs["indent"] = 2
    output = json.dumps(data, **dump_kwargs) + "\n"

    try:
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output)
        else:
            sys.stdout.write(output)
    except OSError as exc:
        print(f"csv2json: cannot write output: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
