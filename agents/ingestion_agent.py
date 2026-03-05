import os
import re
import json
import csv
import io
import xml.etree.ElementTree as ET
import pdfplumber


class IngestionAgent:

    def extract(self, file_path):

        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".txt":
            return self._parse_txt(file_path)

        elif ext == ".json":
            return self._parse_json(file_path)

        elif ext == ".csv":
            return self._parse_csv(file_path)

        elif ext == ".xml":
            return self._parse_xml(file_path)

        elif ext == ".pdf":
            return self._parse_pdf(file_path)

        else:
            raise ValueError("Unsupported file format")

    def _to_float(self, value, default=0.0):
        if value is None:
            return default
        cleaned = str(value).strip().replace(",", "").replace("$", "")
        cleaned = cleaned.replace("O", "0").replace("o", "0")
        try:
            return float(cleaned)
        except ValueError:
            return default

    def _normalize_vendor(self, vendor):
        if isinstance(vendor, dict):
            vendor = vendor.get("name")
        if vendor is None:
            return None
        vendor = str(vendor).strip()
        return vendor or None

    def _normalize_item_name(self, name):
        if name is None:
            return None
        return re.sub(r"\s+", "", str(name).strip())


# TXT PARSER
    def _parse_txt(self, path):

        with open(path, encoding="utf-8") as f:
            text = f.read()

        vendor = None
        amount = 0
        items = []

        vendor_patterns = [
            r"^\s*Vendor:\s*([^\n\r]+)",
            r"^\s*Vndr:\s*([^\n\r]+)",
            r"^\s*FROM:\s*([^\n\r]+)"
        ]

        for p in vendor_patterns:
            m = re.search(p, text, re.IGNORECASE | re.MULTILINE)
            if m:
                vendor = self._normalize_vendor(m.group(1))
                break

        amount_patterns = [
            r"^\s*Total Amount:\s*\$?([-\d,O\.]+)",
            r"^\s*Total:\s*\$?([-\d,O\.]+)",
            r"^\s*TOTAL:\s*\$?([-\d,O\.]+)",
            r"^\s*Amt:\s*\$?([-\d,O\.]+)"
        ]

        for p in amount_patterns:
            m = re.search(p, text, re.IGNORECASE | re.MULTILINE)
            if m:
                amount = self._to_float(m.group(1))
                break

        item_patterns = [
            r"^\s*[-]?\s*([A-Za-z][A-Za-z0-9 ]{1,40})\s+qty:?\s*(-?\d+)",
            r"^\s*[-]?\s*([A-Za-z][A-Za-z0-9 ]{1,40})\s+x(-?\d+)",
            r"^\s*([A-Za-z][A-Za-z0-9 ]{1,40}?)(?:\s+\([^)]*\))?\s+(-?\d+)\s+\$?[\d,O\.]+"
        ]

        for p in item_patterns:
            matches = re.findall(p, text, re.IGNORECASE | re.MULTILINE)

            if matches:
                for name, qty in matches:
                    normalized = self._normalize_item_name(name)
                    if normalized and normalized.lower() not in {"items", "item", "invoice", "total"}:
                        items.append({
                            "name": normalized,
                            "quantity": int(qty)
                        })
                if items:
                    break

        return {
            "vendor": vendor,
            "amount": amount,
            "items": items
        }


# JSON PARSER
    def _parse_json(self, path):

        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        vendor = self._normalize_vendor(data.get("vendor"))
        amount = self._to_float(data.get("total", 0))

        items = []

        for i in data.get("line_items", []):
            items.append({
                "name": self._normalize_item_name(i.get("item")),
                "quantity": int(i.get("quantity", 0))
            })

        return {
            "vendor": vendor,
            "amount": amount,
            "items": items
        }


# CSV PARSER
    def _parse_csv(self, path):

        vendor = None
        items = []
        amount = 0.0

        with open(path, newline="", encoding="utf-8") as f:
            content = f.read()

        rows = list(csv.reader(io.StringIO(content)))
        if not rows:
            return {"vendor": None, "amount": 0.0, "items": []}

        first_row = [c.strip().lower() for c in rows[0]]

        # Supports key/value CSV format like invoice_1006.csv
        if len(first_row) >= 2 and first_row[0] == "field" and first_row[1] == "value":
            current_item = None
            current_qty = None

            for row in rows[1:]:
                if len(row) < 2:
                    continue
                field = row[0].strip().lower()
                value = row[1].strip()

                if field == "vendor":
                    vendor = self._normalize_vendor(value)
                elif field == "item":
                    if current_item and current_qty is not None:
                        items.append({"name": self._normalize_item_name(current_item), "quantity": current_qty})
                    current_item = value
                    current_qty = None
                elif field == "quantity":
                    try:
                        current_qty = int(float(value))
                    except ValueError:
                        current_qty = None
                elif field == "total":
                    amount = self._to_float(value)

            if current_item and current_qty is not None:
                items.append({"name": self._normalize_item_name(current_item), "quantity": current_qty})

            return {
                "vendor": vendor,
                "amount": amount,
                "items": items
            }

        reader = csv.DictReader(io.StringIO(content))
        total_from_summary = None

        for row in reader:

            if not vendor:
                vendor = self._normalize_vendor(row.get("Vendor"))

            item = row.get("Item")
            qty = row.get("Qty")

            if item and qty:
                try:
                    qty_value = int(float(qty))
                    items.append({
                        "name": self._normalize_item_name(item),
                        "quantity": qty_value
                    })
                    amount += self._to_float(row.get("Line Total", 0), 0.0)
                except ValueError:
                    pass

            label = (row.get("Unit Price") or "").strip().lower()
            if label.startswith("total"):
                total_from_summary = self._to_float(row.get("Line Total", 0), 0.0)

        if total_from_summary is not None and total_from_summary > 0:
            amount = total_from_summary

        return {
            "vendor": vendor,
            "amount": amount,
            "items": items
        }


# XML PARSER
    def _parse_xml(self, path):

        tree = ET.parse(path)
        root = tree.getroot()

        vendor = self._normalize_vendor(root.findtext("./header/vendor"))
        amount = self._to_float(root.findtext("./totals/total"), 0.0)

        items = []

        for item in root.findall("./line_items/item"):
            items.append({
                "name": self._normalize_item_name(item.findtext("name")),
                "quantity": int(item.findtext("quantity") or 0)
            })

        return {
            "vendor": vendor,
            "amount": amount,
            "items": items
        }


# PDF PARSER
    def _parse_pdf(self, path):

        text = ""

        with pdfplumber.open(path) as pdf:
            for p in pdf.pages:
                page_text = p.extract_text()
                if page_text:
                    text += page_text + "\n"

        vendor = None
        amount = 0
        items = []

        m = re.search(r"^(?:Vendor|FROM):\s*([^\n\r]+)", text, re.IGNORECASE | re.MULTILINE)

        if m:
            vendor = m.group(1).strip()
            vendor = re.sub(r"\s+Due:\s*.*$", "", vendor, flags=re.IGNORECASE).strip()
            vendor = self._normalize_vendor(vendor)

        m = re.search(r"^(?:Grand\s+)?Total[:\s]+\$?([\d,O\.]+)", text, re.IGNORECASE | re.MULTILINE)

        if m:
            amount = self._to_float(m.group(1), 0.0)

        matches = re.findall(
            r"^\s*([A-Za-z][A-Za-z0-9 ]{1,30})\s+(\d+)\s+\$?[\d,O\.]+\s+\$?[\d,O\.]+",
            text,
            re.IGNORECASE | re.MULTILINE,
        )

        for name, qty in matches:
            normalized = self._normalize_item_name(name)
            if normalized and normalized.lower() not in {"item", "subtotal", "total", "tax"}:
                items.append({
                    "name": normalized,
                    "quantity": int(qty)
                })

        return {
            "vendor": vendor,
            "amount": amount,
            "items": items
        }
