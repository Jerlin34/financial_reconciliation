import pandas as pd

class CleaningAgent:
    def clean(self, df: pd.DataFrame, source: str) -> pd.DataFrame:
        df = df.copy()

        # Case 1: If invoice id already exists
        if any(col.lower() in ['invoice id', 'invoice', 'inv'] for col in df.columns):
            # normalize column name
            for col in df.columns:
                if col.lower() in ['invoice id', 'invoice', 'inv']:
                    df.rename(columns={col: 'invoice_id'}, inplace=True)
                    break
            df['invoice_id'] = df['invoice_id'].astype(str).str.strip()

        # Case 2: Otherwise, try extracting from description/narration
        else:
            possible_cols = ['description', 'narration', 'details', 'particulars', 'desc']
            desc_col = None
            for col in df.columns:
                if col.lower() in possible_cols:
                    desc_col = col
                    break

            if desc_col is None:
                raise ValueError(
                    f"No invoice id or description-like column found in {source} dataset. "
                    f"Available: {df.columns.tolist()}"
                )

            df['invoice_id'] = df[desc_col].astype(str).str.extract(r'(INV\d+)', expand=False)

        # Mark duplicates
        df['is_duplicate'] = df.duplicated(subset=['invoice_id'], keep='first')

        return df
