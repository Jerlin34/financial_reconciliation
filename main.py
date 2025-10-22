from agents.cleaning_agent import CleaningAgent
from agents.reconciliation_agent import ReconciliationAgent
import pandas as pd
import pdfplumber

def pdf_to_excel(pdf_path, excel_path):
    all_data = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                df = pd.DataFrame(table[1:], columns=table[0])
                all_data.append(df)

    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)
        final_df.columns = [col.strip() for col in final_df.columns]
        final_df.to_excel(excel_path, index=False)
        print(f"PDF converted to Excel: {excel_path}")
    else:
        print("No tables found in PDF.")

def run_pipeline():
    print("🚀 Pipeline started...\n")

    # Convert bank PDF to Excel automatically
    pdf_to_excel("data/bank_statement.pdf", "data/bank_data.xlsx")

    # Load data
    erp_df = pd.read_excel("data/erp_data.xlsx")
    bank_df = pd.read_excel("data/bank_data.xlsx")

    # Clean data
    cleaner = CleaningAgent()
    erp_clean = cleaner.clean(erp_df, source="ERP")
    bank_clean = cleaner.clean(bank_df, source="Bank")

    # Reconcile
    recon_agent = ReconciliationAgent()
    results = recon_agent.reconcile(erp_clean, bank_clean)

    # Preview of reconciled data
    print("\nPreview of reconciled data:")
    print(results.head())

if __name__ == "__main__":
    run_pipeline()
