import pdfplumber
import pandas as pd
import os

def pdf_to_excel(pdf_path, excel_path="data/bank_data.xlsx"):
    """
    Converts a tabular bank statement PDF to Excel.
    Args:
        pdf_path (str): Path to the PDF file.
        excel_path (str): Output path for Excel file.
    """
    all_data = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # Extract table from the page
            tables = page.extract_tables()
            for table in tables:
                # Convert table to DataFrame
                df = pd.DataFrame(table[1:], columns=table[0])
                all_data.append(df)

    # Combine all pages
    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)

        # Clean column names
        final_df.columns = [col.strip() for col in final_df.columns]

        # Optional: convert Amount column to numeric
        if "Amount" in final_df.columns:
            final_df["Amount"] = final_df["Amount"].str.replace(",", "").astype(float)

        # Save to Excel
        os.makedirs(os.path.dirname(excel_path), exist_ok=True)
        final_df.to_excel(excel_path, index=False)
        print(f"✅ PDF converted to Excel successfully: {excel_path}")
        return final_df
    else:
        print("⚠️ No tables found in PDF.")
        return None

# Example usage
if __name__ == "__main__":
    pdf_file = "/mnt/data/bank_statement.pdf"  # path to your PDF
    pdf_to_excel(pdf_file)
