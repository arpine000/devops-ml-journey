# tests/test_cleaning.py
import pandas as pd
import pytest

from churn.cleaning import churn_rate_by, clean


@pytest.fixture
def raw() -> pd.DataFrame:                    # tiny hand-made frame: fast, no file I/O
    return pd.DataFrame({
        "customerID": ["a", "b", "c"],
        "tenure": [0, 5, 10],
        "Contract": ["Month-to-month", "Month-to-month", "Two year"],
        "TotalCharges": [" ", "100.5", "900"],
        "Churn": ["No", "Yes", "No"],
    })


def test_blank_total_charges_for_new_customer_becomes_zero(raw):
    df = clean(raw)
    assert df["TotalCharges"].tolist() == [0.0, 100.5, 900.0]
    assert df["TotalCharges"].dtype == "float64"


def test_churn_is_binary_int(raw):
    assert clean(raw)["Churn"].tolist() == [0, 1, 0]


def test_blank_total_for_existing_customer_raises(raw):
    raw.loc[1, "TotalCharges"] = " "
    with pytest.raises(ValueError):
        clean(raw)


def test_churn_rate_by(raw):
    assert churn_rate_by(clean(raw), "Contract") == {"Month-to-month": 0.5, "Two year": 0.0}