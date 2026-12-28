# app/main.py
"""Tiny churn-stats API: one real endpoint plus a health check."""
from contextlib import asynccontextmanager
from typing import Literal

import pandas as pd
from fastapi import FastAPI

from churn.cleaning import CLEAN_PATH, churn_rate_by

# Literal = an allow-list; anything else is rejected with 422 before your code runs
GroupColumn = Literal["Contract", "InternetService", "PaymentMethod", "SeniorCitizen"]
state: dict[str, pd.DataFrame] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    state["df"] = pd.read_csv(CLEAN_PATH)     # startup (like work before app.Run())
    yield
    state.clear()                             # shutdown


app = FastAPI(title="Churn stats", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str | int]:
    return {"status": "ok", "rows": len(state["df"])}


@app.get("/churn-rate")
def churn_rate(by: GroupColumn = "Contract") -> dict[str, object]:
    # TODO: return {"by": by, "overall": <overall churn rate, 4 dp>, "rates": churn_rate_by(...)}
    df = state["df"]                                   # loaded once in lifespan, read from memory here
    return {
        "by": by,
        "overall": round(float(df["Churn"].mean()), 4),   # share of all customers who churned
        "rates": churn_rate_by(df, by),                  # per-group rates, highest first
    }