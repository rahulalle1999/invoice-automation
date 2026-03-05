import os
import subprocess

folder = "data/invoices"

files = sorted(os.listdir(folder))

for f in files:

    path = os.path.join(folder, f)

    print("\n==============================")
    print("Testing:", f)
    print("==============================")

    subprocess.run([
        "python",
        "main.py",
        "--invoice_path",
        path
    ])