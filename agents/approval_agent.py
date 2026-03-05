class ApprovalAgent:

    LIMIT = 10000

    def approve(self, invoice, issues):

        if issues:
            return {
                "decision": "REJECT",
                "reason": issues
            }

        if invoice["amount"] > self.LIMIT:

            return {
                "decision": "REJECT",
                "reason": "Amount exceeds approval limit"
            }

        return {
            "decision": "APPROVE",
            "reason": "Invoice looks valid"
        }