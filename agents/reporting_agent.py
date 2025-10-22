import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
from pathlib import Path

class ReportingAgent:
    def save_outputs(self, erp, bank, reconciled, metrics):
        out = Path("data")
        erp.to_excel(out / "erp_cleaned.xlsx", index=False)
        bank.to_excel(out / "bank_cleaned.xlsx", index=False)
        reconciled.to_excel(out / "reconciled_dataset.xlsx", index=False)

        c = canvas.Canvas(str(out / "bank_statement.pdf"), pagesize=A4)
        c.drawString(100, 800, "Bank Reconciliation Report")
        c.drawString(100, 780, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        y = 750
        for k, v in metrics.items():
            c.drawString(100, y, f"{k}: {v}")
            y -= 20
        c.save()
 