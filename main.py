from fastapi import FastAPI
from pydantic import BaseModel
from ml_model import load_model

app = FastAPI()
model = load_model()

class SensorData(BaseModel):
    temperature: float
    humidity: float
    light: float

@app.get("/")
def home():
    return {"status": "ESP32 Smart Irrigation Server Running"}

@app.post("/predict")
def predict(data: SensorData):
    X = [[data.temperature, data.humidity, data.light]]
    moisture = model.predict(X)[0]
    return {"predicted_moisture": moisture}
