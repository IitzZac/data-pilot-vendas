from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/sales.csv")
CLEAN_PATH = Path("data/sales_clean.csv")


def prepare_sales_data(raw_path: Path = RAW_PATH, clean_path: Path = CLEAN_PATH) -> pd.DataFrame:
    df = pd.read_csv(raw_path)

    df = df.drop_duplicates().copy()
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.dropna(subset=["data", "pedido_id", "cliente_id", "quantidade", "preco_unitario"])

    df["status"] = df["status"].astype(str).str.strip().str.lower()
    df["categoria"] = df["categoria"].astype(str).str.strip()
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0.0)
    df["receita"] = df["quantidade"] * df["preco_unitario"]

    clean_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_path, sep=";", decimal=",", index=False)
    return load_clean_sales_data(clean_path)


def load_clean_sales_data(clean_path: Path = CLEAN_PATH) -> pd.DataFrame:
    df = pd.read_csv(clean_path, sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    df["categoria"] = df["categoria"].astype(str).str.strip()
    return df