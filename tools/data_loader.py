import pandas as pd

MAX_ROWS = 5000

REQUIRED_COLUMNS = {
    "date",
    "amount",
    "category",
    "type"
}

ALLOWED_TYPES = {
    "income",
    "expense"
}


def load_csv(file):

    # Extra server-side extension validation
    if not file.name.lower().endswith(".csv"):
        raise ValueError("Only CSV files are allowed")

    try:
        df = pd.read_csv(file)

    except Exception:
        raise ValueError("Invalid or corrupted CSV file")

    # Empty file check
    if df.empty:
        raise ValueError("Uploaded CSV is empty")

    # Row limit check
    if len(df) > MAX_ROWS:
        raise ValueError(
            f"CSV exceeds allowed row limit of {MAX_ROWS} rows"
        )

    # Normalize column names
    df.columns = [col.strip().lower() for col in df.columns]

    # Required columns validation
    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(missing)}"
        )

    # Amount validation
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    if df["amount"].isnull().all():
        raise ValueError(
            "Amount column contains no valid numeric values"
        )

    df = df.dropna(subset=["amount"])

    # Prevent unrealistic values
    if (df["amount"].abs() > 1_000_000_000).any():
        raise ValueError(
            "Amount values exceed allowed limit"
        )

    # Date validation
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce",
    )

    # Normalize time component
    df["date"] = df["date"].dt.normalize()

    if df["date"].isnull().all():
        raise ValueError(
            "Date column contains no valid dates"
        )

    df = df.dropna(subset=["date"])

    # String sanitization
    df["category"] = (
        df["category"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["type"] = (
        df["type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Validate transaction type
    invalid_types = set(df["type"]) - ALLOWED_TYPES

    if invalid_types:
        raise ValueError(
            f"Invalid transaction types: {', '.join(invalid_types)}"
        )

    return df