# server.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import numpy as np
import uvicorn
import os

MODEL_PATH = "irrigation_model.pkl"

class RequestData(BaseModel):
    soil: float   # soil percent 0-100
    temp: float
    humi: float
    lux: float
    rain: int
    water: float

app = FastAPI(title="Irrigation ML Server")

# Load model once
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file {MODEL_PATH} not found. Run generate_and_train.py first.")

model = joblib.load(MODEL_PATH)
print("Model loaded:", MODEL_PATH)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
def predict(payload: RequestData):
    # Validate inputs (simple)
    try:
        x = np.array([[ payload.soil, payload.temp, payload.humi, payload.lux, int(payload.rain), payload.water ]], dtype=float)
        # Model predict returns 0/1
        y = model.predict(x)[0]
        # Return plain text '0' or '1' for compatibility with ESP32 code
        return str(int(y))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # For local testing; in production run via uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
