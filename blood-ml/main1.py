from typing import Optional

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Donor availability service")

FEATURES = [
    "days_since_last_donation",
    "total_donations",
    "months_since_first_donation",
    "show_rate",
]

model = joblib.load("final_model_simple.pkl")


class DonorFeatures(BaseModel):
    days_since_last_donation: Optional[float] = Field(None, ge=0)
    total_donations: int = Field(..., ge=0)
    months_since_first_donation: Optional[float] = Field(None, ge=0)
    show_rate: Optional[float] = Field(None, ge=0, le=1)


class Prediction(BaseModel):
    accept_percent: float
    refuse_percent: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=Prediction)
def predict(d: DonorFeatures):
    # None -> NaN, pour que l'imputeur du pipeline utilise la médiane
    row = {k: (np.nan if v is None else v) for k, v in d.model_dump().items()}
    df = pd.DataFrame([row], columns=FEATURES).astype(float)

    proba = model.predict_proba(df)[0]   # [P(No), P(Yes)]

    accept = round(float(proba[1]) * 100, 1)
    refuse = round(100 - accept, 1)      # garantit accept + refuse = 100

    return {"accept_percent": accept, "refuse_percent": refuse}