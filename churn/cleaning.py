

"""Load and clean the Telco Customer Churn dataset."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent          # repo root, works from any folder
RAW_PATH = ROOT / "data" / "raw" / "telco-churn.csv"
CLEAN_PATH = ROOT / "data" / "processed" / "telco-churn-clean.csv"


def load_raw(path: Path = RAW_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    if df.shape[1] != 21:
        raise ValueError(f"expected 21 columns, got {df.shape[1]}")
    return df


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()                                    # never mutate the caller's frame
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    new_customers = df["TotalCharges"].isna() & (df["tenure"] == 0)
    df.loc[new_customers, "TotalCharges"] = 0.0
    if df["TotalCharges"].isna().any():
        raise ValueError("TotalCharges has blanks for customers with tenure > 0")

    df["Churn"] = df["Churn"].map({"Yes": 1, "No": 0})
    if df["Churn"].isna().any():
        raise ValueError("Churn contains values other than Yes/No")
    df["Churn"] = df["Churn"].astype("int64")

    if df["customerID"].duplicated().any():
        raise ValueError("duplicate customerID")
    return df


def churn_rate_by(df: pd.DataFrame, column: str) -> dict[str, float]:
    rates = df.groupby(column)["Churn"].mean().sort_values(ascending=False)
    return {str(k): round(float(v), 4) for k, v in rates.items()}


if __name__ == "__main__":
    cleaned = clean(load_raw())
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(CLEAN_PATH, index=False)
    print(f"saved {CLEAN_PATH} rows={len(cleaned)} churn_rate={cleaned['Churn'].mean():.4f}")
