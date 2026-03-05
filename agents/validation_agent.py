import sqlite3


class ValidationAgent:

    def validate(self, invoice):

        issues = []

        vendor = invoice.get("vendor")
        amount = invoice.get("amount", 0)
        items = invoice.get("items") or []

        if not vendor or not str(vendor).strip():
            issues.append("vendor missing")

        try:
            amount_value = float(amount)
        except (TypeError, ValueError):
            amount_value = 0

        if amount_value <= 0:
            issues.append("amount invalid")

        if not items:
            issues.append("items missing")
            return issues

        conn = sqlite3.connect("inventory.db")
        cur = conn.cursor()

        for item in items:

            name = item.get("name")
            qty = item.get("quantity")

            if not name:
                issues.append("item name missing")
                continue

            try:
                qty = int(qty)
            except (TypeError, ValueError):
                issues.append(f"{name} invalid quantity")
                continue

            if qty <= 0:
                issues.append(f"{name} invalid quantity")
                continue

            cur.execute("SELECT quantity FROM inventory WHERE name=?", (name,))
            row = cur.fetchone()

            if not row:
                issues.append(f"{name} not found in inventory")

            elif qty > row[0]:
                issues.append(f"{name} quantity exceeds stock")

        conn.close()

        return issues
