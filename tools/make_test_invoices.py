"""
Create fictional test invoices in data/input.

    python tools/make_test_invoices.py        # 12 invoices
    python tools/make_test_invoices.py 50     # 50 invoices
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from invoice_reader.testdata import OUT_DIR, generate  # noqa: E402

count = int(sys.argv[1]) if len(sys.argv) > 1 else 12
made = generate(count)
for name, note in made:
    print(f"Created {name}" + (f"   <- deliberate error: {note}" if note else ""))
print(f"\n{len(made)} test invoices in {OUT_DIR}")
