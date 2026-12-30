#!/usr/bin/env python3

from pathlib import Path
import csv
import re
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "exports" / "lot-21-logiciel-pao-montants.csv"
XLSX_PATH = ROOT / "exports" / "lot-21-logiciel-pao-montants.xlsx"
HEADERS = [
    "Lot (s)",
    "Ville de Troyes Montant maximum HT annuel",
    "TCM Montant maximum HT annuel",
    "Maison du Boulanger Montant maximum HT annuel",
    "CMAS Montant maximum HT annuel",
]
LOT = "Lot n° 21 – Logiciel PAO"
DISPLAY_AMOUNTS = ["6 300 €", "6 300 €", "1 000 €", ""]
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def cell_value(cell):
    inline = cell.find("m:is/m:t", NS)
    if inline is not None:
        return inline.text or ""
    value = cell.find("m:v", NS)
    return None if value is None else value.text


csv_bytes = CSV_PATH.read_bytes()
require(csv_bytes.startswith(b"\xef\xbb\xbf"), "CSV must include a UTF-8 BOM")
with CSV_PATH.open(encoding="utf-8-sig", newline="") as handle:
    csv_rows = list(csv.reader(handle))
require(
    csv_rows == [HEADERS, [LOT, *DISPLAY_AMOUNTS]],
    f"Unexpected CSV content: {csv_rows!r}",
)
require(all(len(row) == 5 for row in csv_rows), "CSV must have 5 columns")
require(csv_rows[1][-1] == "", "CMAS must remain blank in CSV")

with zipfile.ZipFile(XLSX_PATH) as archive:
    require(archive.testzip() is None, "Corrupt XLSX ZIP member")
    names = set(archive.namelist())
    required_parts = {
        "[Content_Types].xml",
        "_rels/.rels",
        "xl/workbook.xml",
        "xl/_rels/workbook.xml.rels",
        "xl/styles.xml",
        "xl/worksheets/sheet1.xml",
    }
    require(required_parts <= names, "Missing XLSX package parts")
    require(not any(name.startswith("xl/externalLinks/") for name in names), "Unexpected external links")
    require("xl/vbaProject.bin" not in names, "Unexpected macro content")
    for name in names:
        if name.endswith(".xml") or name.endswith(".rels"):
            ET.fromstring(archive.read(name))

    workbook = ET.fromstring(archive.read("xl/workbook.xml"))
    sheet = workbook.find("m:sheets/m:sheet", NS)
    require(sheet is not None and sheet.get("name") == "Lot 21", "Unexpected worksheet name")

    worksheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    require(worksheet.find("m:dimension", NS).get("ref") == "A1:E2", "Unexpected worksheet dimensions")
    require(worksheet.find("m:autoFilter", NS).get("ref") == "A1:E2", "Missing table filter")
    pane = worksheet.find("m:sheetViews/m:sheetView/m:pane", NS)
    require(pane is not None and pane.get("state") == "frozen", "Header row is not frozen")
    xml_rows = worksheet.findall("m:sheetData/m:row", NS)
    require(len(xml_rows) == 2, "XLSX must contain one header and one data row")

    actual_rows = []
    for row in xml_rows:
        cells = {re.match(r"[A-Z]+", cell.get("r")).group(): cell for cell in row.findall("m:c", NS)}
        require(set(cells) == set("ABCDE"), "XLSX rows must have 5 cells")
        actual_rows.append([cell_value(cells[column]) for column in "ABCDE"])
    require(
        actual_rows == [HEADERS, [LOT, "6300", "6300", "1000", None]],
        f"Unexpected XLSX content: {actual_rows!r}",
    )
    for column in "BCD":
        cell = xml_rows[1].find(f"m:c[@r='{column}2']", NS)
        require(cell.get("t") in (None, "n"), f"Amount {column}2 must be numeric")
        require(cell.find("m:f", NS) is None, "Unexpected formula")
    require(actual_rows[1][-1] is None, "CMAS must remain blank in XLSX")

    styles = ET.fromstring(archive.read("xl/styles.xml"))
    currency = styles.find("m:numFmts/m:numFmt[@numFmtId='164']", NS)
    require(currency is not None and "€" in currency.get("formatCode", ""), "Missing euro number format")

    xml_text = "\n".join(
        archive.read(name).decode("utf-8")
        for name in names
        if name.endswith(".xml") or name.endswith(".rels")
    )

for forbidden in ("Sami", "Halawa", "Bruno", "Baudoux", "Cristo de la Victoria", "ES02558168Q"):
    require(forbidden not in csv_bytes.decode("utf-8-sig"), f"Personal data leaked into CSV: {forbidden}")
    require(forbidden not in xml_text, f"Personal data leaked into XLSX: {forbidden}")

print(
    f"PASS: CSV and XLSX reopened successfully; 5 columns, 3 numeric euro amounts "
    f"and blank CMAS validated ({CSV_PATH.stat().st_size} + {XLSX_PATH.stat().st_size} bytes)"
)
