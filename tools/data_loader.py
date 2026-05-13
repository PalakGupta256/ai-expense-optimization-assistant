import pandas as pd

def load_csv(file):
    df = pd.read_csv(file)

    required_columns = ["date", "amount", "category", "type"]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(missing)}"
        )

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["amount"])

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    df["category"] = df["category"].astype(str)
    df["type"] = df["type"].astype(str)

    return df