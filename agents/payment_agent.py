class PaymentAgent:

    def pay(self, invoice):

        print(f"Paid {invoice['amount']} to {invoice['vendor']}")