import argparse

from agents.ingestion_agent import IngestionAgent
from agents.validation_agent import ValidationAgent
from agents.approval_agent import ApprovalAgent
from agents.payment_agent import PaymentAgent


def run(invoice_path):

    ingestion = IngestionAgent()
    validation = ValidationAgent()
    approval = ApprovalAgent()
    payment = PaymentAgent()

    print("\n--- INGESTION ---")

    invoice = ingestion.extract(invoice_path)

    print(invoice)

    print("\n--- VALIDATION ---")

    issues = validation.validate(invoice)

    print(issues)

    print("\n--- APPROVAL ---")

    decision = approval.approve(invoice, issues)

    print(decision)

    if decision["decision"] == "APPROVE":

        print("\n--- PAYMENT ---")

        payment.pay(invoice)

    else:
        print("Invoice rejected")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--invoice_path", required=True)

    args = parser.parse_args()

    run(args.invoice_path)