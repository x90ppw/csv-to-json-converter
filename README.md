# csv-to-json-converter

A tiny zero-dependency Python CLI that converts CSV to JSON.

## Features

- Reads a CSV file or stdin, writes a JSON file or stdout
- Auto-detects the delimiter (comma, semicolon, tab, or pipe)
- Types values automatically: `42` → number, `true` → boolean, empty → `null`
- Handles duplicate or blank header names (`name`, `name_2`, …)
- Handles UTF-8 with BOM, quoted fields, and ragged rows

## Usage

```bash
python3 csv2json.py data.csv                  # print JSON to stdout
python3 csv2json.py data.csv -o data.json     # write to a file
cat data.csv | python3 csv2json.py             # read from stdin
python3 csv2json.py data.csv --compact        # minified JSON
python3 csv2json.py data.csv --no-header      # rows become arrays
python3 csv2json.py data.csv --delimiter ';'  # force a delimiter
python3 csv2json.py data.csv --no-coerce      # keep every cell a string
```

## Example

Input (`sample.csv`):

```csv
name,age,active
Ada,36,true
Grace,29,false
```

Output:

```json
[
  {
    "name": "Ada",
    "age": 36,
    "active": true
  },
  {
    "name": "Grace",
    "age": 29,
    "active": false
  }
]
```

## Requirements

Python 3.9+ (standard library only, no packages to install).
