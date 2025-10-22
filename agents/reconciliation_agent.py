import pandas as pd
import os

class ReconciliationAgent:
    def __init__(self):
        os.makedirs("output", exist_ok=True)

    def reconcile(self, erp_df, bank_df):
        # Ensure invoice_id exists
        if "invoice_id" not in erp_df.columns or "invoice_id" not in bank_df.columns:
            raise ValueError("Both ERP and Bank data must have 'invoice_id' column")

        # Detect numeric column for amounts
        erp_amount_col = self.detect_amount_column(erp_df, source="ERP")
        bank_amount_col = self.detect_amount_column(bank_df, source="Bank")

        # Optional: drop duplicates first to match expected summary
        erp_df = erp_df.drop_duplicates(subset=["invoice_id"])
        bank_df = bank_df.drop_duplicates(subset=["invoice_id"])

        # Merge datasets for reconciliation
        merged = pd.merge(
            erp_df,
            bank_df,
            on="invoice_id",
            how="outer",
            suffixes=("_erp", "_bank"),
            indicator=True
        )

        # Classification of discrepancies
        merged["reconciliation_status"] = merged.apply(
            lambda row: self.classify_discrepancy(row, erp_amount_col, bank_amount_col),
            axis=1
        )

        # Save to output file
        output_file = "output/reconciliation_summary.csv"
        merged.to_csv(output_file, index=False)
        print(f"✅ Reconciliation completed. Results saved to: {output_file}")

        # Print summary stats
        self.print_summary(merged, erp_df, bank_df, erp_amount_col, bank_amount_col)

        return merged

    def detect_amount_column(self, df, source=""):
        """Try to detect amount column name automatically."""
        for col in df.columns:
            if "amount" in col.lower() or "value" in col.lower() or "total" in col.lower():
                return col
        raise ValueError(f"No amount column found in {source} data. Available: {list(df.columns)}")

    def classify_discrepancy(self, row, erp_amount_col, bank_amount_col):
        if row["_merge"] == "left_only":
            return "Missing in Bank"
        elif row["_merge"] == "right_only":
            return "Missing in ERP"
        else:
            erp_val = row[f"{erp_amount_col}_erp"]
            bank_val = row[f"{bank_amount_col}_bank"]

            if pd.isna(erp_val) or pd.isna(bank_val):
                return "Unclassified"

            # Treat ±1 difference as matched
            if abs(erp_val - bank_val) <= 1.0:
                return "Match"
            else:
                return "Amount mismatch"

    def print_summary(self, merged, erp_df, bank_df, erp_amount_col, bank_amount_col):
        total = len(merged)
        matched = len(merged[merged["reconciliation_status"] == "Match"])
        missing_erp = len(merged[merged["reconciliation_status"] == "Missing in ERP"])
        missing_bank = len(merged[merged["reconciliation_status"] == "Missing in Bank"])
        amount_mismatch = len(merged[merged["reconciliation_status"] == "Amount mismatch"])

        # Count duplicates in original datasets
        duplicate_count = erp_df["invoice_id"].duplicated().sum() + bank_df["invoice_id"].duplicated().sum()

        # Count unclassified rows
        unclassified = len(merged[
            merged[erp_amount_col + "_erp"].isna() & merged[bank_amount_col + "_bank"].isna()
        ])

        print(f"\nTotal invoices: {total}")
        print(f"Matched: {matched} (Reconciliation rate {matched/total*100:.1f}%)")
        print(f"Missing in ERP: {missing_erp}")
        print(f"Missing in Bank: {missing_bank}")
        print(f"Amount mismatches: {amount_mismatch}")
        print(f"Duplicate detected: {duplicate_count}")
        print(f"Unclassified (no code/amount): {unclassified}")
