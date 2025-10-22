import pandas as pd

class SchemaAgent:
    def __init__(self, erp_path, bank_path):
        self.erp_path = erp_path
        self.bank_path = bank_path

    def run(self):
        erp = pd.read_excel(self.erp_path)
        bank = pd.read_excel(self.bank_path)
        erp.columns = [c.lower().strip() for c in erp.columns]
        bank.columns = [c.lower().strip() for c in bank.columns]
        return erp, bank
