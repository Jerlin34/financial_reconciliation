from flask import Flask, render_template, request, jsonify
import os
import pandas as pd
import pdfplumber
from agents.cleaning_agent import CleaningAgent
from agents.reconciliation_agent import ReconciliationAgent

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Route for homepage
@app.route("/")
def home():
    return render_template("index.html")

# Route to handle uploads
@app.route("/upload", methods=["POST"])
def upload_files():
    try:
        bank_file = request.files["bank_file"]
        erp_file = request.files["erp_file"]

        bank_path = os.path.join(UPLOAD_FOLDER, bank_file.filename)
        erp_path = os.path.join(UPLOAD_FOLDER, erp_file.filename)

        bank_file.save(bank_path)
        erp_file.save(erp_path)

        # Convert PDF → Excel
        bank_excel_path = os.path.join(UPLOAD_FOLDER, "bank_data.xlsx")
        all_data = []
        with pdfplumber.open(bank_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    df = pd.DataFrame(table[1:], columns=table[0])
                    all_data.append(df)
        if all_data:
            final_df = pd.concat(all_data, ignore_index=True)
            final_df.columns = [col.strip() for col in final_df.columns]
            final_df.to_excel(bank_excel_path, index=False)
        else:
            return jsonify({"status": "error", "message": "No tables found in PDF."})

        # Clean & reconcile
        erp_df = pd.read_excel(erp_path)
        bank_df = pd.read_excel(bank_excel_path)

        cleaner = CleaningAgent()
        erp_clean = cleaner.clean(erp_df, source="ERP")
        bank_clean = cleaner.clean(bank_df, source="Bank")

        recon_agent = ReconciliationAgent()
        results_df = recon_agent.reconcile(erp_clean, bank_clean)

        results_json = results_df.head(10).to_dict(orient="records")
        return jsonify({"status": "success", "results": results_json})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

if __name__ == "__main__":
    app.run(debug=True)
