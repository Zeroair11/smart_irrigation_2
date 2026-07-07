from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
import sqlite3
import joblib
import pandas as pd
from typing import Optional 

# --- Cấu hình ---
MODEL_PATH = "ml_model.pkl"
API_TOKEN = "ESP32_SECRET_KEY"  # token để ESP32 gửi dữ liệu
DB_FILE = "sensor_logs.db"

# Load model ML
model = joblib.load(MODEL_PATH)

# FastAPI app
app = FastAPI(title="Smart Irrigation Server")

# --- Models ---
class SensorInput(BaseModel):
    soil: int
    temp: float
    hum: float
    light: int
    rain: int
    water_level: int

# --- Authentication ---
def verify_token(x_api_key: Optional[str] = Header(None)):
    if x_api_key != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid API Key")

# --- Database ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs(
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            soil INT,
            temp REAL,
            hum REAL,
            light INT,
            rain INT,
            water_level INT,
            pump_state INT
        )
    ''')
    conn.commit()
    conn.close()

def log_to_db(data: SensorInput, pump_state: int):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO logs(soil,temp,hum,light,rain,water_level,pump_state)
        VALUES (?,?,?,?,?,?,?)
    ''', (data.soil, data.temp, data.hum, data.light,
          data.rain, data.water_level, pump_state))
    conn.commit()
    conn.close()
    print(f"[DB] Logged data: {data.dict()} -> pump_state: {pump_state}")

# --- Endpoints ---
@app.post("/sensor_data", dependencies=[Depends(verify_token)])
def receive_data(data: SensorInput):
    # Chuyển dữ liệu sang DataFrame để ML không cảnh báo
    features_df = pd.DataFrame([data.dict()])
    pump_pred = int(model.predict(features_df)[0])

    # Log vào database
    log_to_db(data, pump_pred)
    print(f"[SERVER] Received data: {data.dict()}, predicted pump: {pump_pred}")
    return {"pump": pump_pred}

@app.get("/view_logs", dependencies=[Depends(verify_token)])
def view_logs(limit: int = 20):
    """Xem dữ liệu log gần nhất, mặc định 20 dòng"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM logs ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    # Trả về dạng dict
    columns = ["timestamp","soil","temp","hum","light","rain","water_level","pump_state"]
    logs = [dict(zip(columns, row)) for row in rows]
    return logs

@app.post("/clear_logs", dependencies=[Depends(verify_token)])
def clear_logs():
    """Xóa toàn bộ logs"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM logs")
    conn.commit()
    conn.close()
    print("[DB] Cleared all logs")
    return {"status": "cleared"}

@app.get("/count_logs", dependencies=[Depends(verify_token)])
def count_logs():
    """Đếm số lượng logs hiện tại"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM logs")
    count = c.fetchone()[0]
    conn.close()
    return {"count": count}

@app.get("/status", dependencies=[Depends(verify_token)])
def status():
    """Trạng thái server và số lượng logs"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM logs")
    count = c.fetchone()[0]
    conn.close()
    return {
        "server": "running",
        "model_loaded": MODEL_PATH,
        "log_count": count
    }

# --- Khởi tạo database ---
init_db()
