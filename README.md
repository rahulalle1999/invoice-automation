INVOICE AUTOMATION SYSTEM

This project implements an automated invoice processing system that ingests invoices from multiple formats, validates them against inventory rules, determines approval decisions, and simulates payment processing.

The system uses a simple agent-based architecture where each agent handles a specific step in the workflow.

ARCHITECTURE OVERVIEW

The system contains four main agents:

Ingestion Agent
Reads invoices from different file formats and extracts structured data such as vendor name, total amount, and line items.

Validation Agent
Checks the invoice against inventory rules.
Validates item quantities and detects unknown products.

Approval Agent
Approves invoices that pass validation rules and rejects invoices that contain errors or exceed approval limits.

Payment Agent
Simulates invoice payment and prints a payment confirmation message.

WORKFLOW

Invoice File
→ Ingestion Agent
→ Validation Agent
→ Approval Agent
→ Payment Agent

SUPPORTED INVOICE FORMATS

The ingestion agent supports the following formats:

TXT invoices
JSON invoices
CSV invoices
XML invoices
PDF invoices

PROJECT STRUCTURE

galatiq-case-invoices

agents

ingestion_agent.py

validation_agent.py

approval_agent.py

payment_agent.py

data

invoices

main.py
setup_db.py
test_all_invoices.py
README.md

SETUP INSTRUCTIONS

Install Dependencies

Install the required Python library:

pip install pdfplumber

Setup Inventory Database

Run the following command to create the inventory database:

python setup_db.py

This will create a SQLite database containing available inventory quantities.

Run a Single Invoice

Example command:

python main.py --invoice_path data/invoices/invoice_1001.txt

Run All Test Invoices

To run the full test suite:

python test_all_invoices.py

VALIDATION RULES

The validation agent enforces the following rules:

Item must exist in inventory

Item quantity must be greater than zero

Requested quantity cannot exceed available inventory

Example validation errors:

GadgetX quantity exceeds stock
WidgetC not found in inventory
WidgetA invalid quantity

APPROVAL RULES

Invoices are rejected if:

Validation errors exist

Total invoice amount exceeds the approval threshold

Approval limit:
$10,000

EXAMPLE OUTPUT

--- INGESTION ---
{'vendor': 'Widgets Inc.', 'amount': 5000.0, 'items': [{'name': 'WidgetA', 'quantity': 10}]}

--- VALIDATION ---
[]

--- APPROVAL ---
{'decision': 'APPROVE', 'reason': 'Invoice looks valid'}

--- PAYMENT ---
Paid 5000.0 to Widgets Inc.

TECHNOLOGIES USED

Python
SQLite
Regex Parsing
CSV / JSON / XML Processing
PDF Extraction using pdfplumber

FUTURE IMPROVEMENTS

Possible enhancements include:

OCR support for scanned invoices

Fraud detection rules

Vendor verification

Integration with accounting systems

Machine learning based invoice classification