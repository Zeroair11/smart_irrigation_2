from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3
import joblib

app = FastAPI()

# ---------------------------------------------------------
# LOAD MACHINE LEARNING MODEL
# ---------------------------------------------------------
MODEL_PATH = "ml_model.pkl"
model = joblib.load(MODEL_PATH)

# ---------------------------------------------------------
# REQUEST BODY MODEL
# ---------------------------------------------------------
class SensorInput(BaseModel):
    soil: int
    temp: float
    hum: float
    light: int
    rain: int
    water_level: int

# ---------------------------------------------------------
# DATABASE LOGGING FUNCTION
# ---------------------------------------------------------
def log_to_db(data: SensorInput, pump_state: int):
    conn = sqlite3.connect("sensor_logs.db")
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS logs (
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    soil INT, 
                    temp REAL, 
                    hum REAL, 
                    light INT, 
                    rain INT,
                    water_level INT, 
                    pump_state INT
                )''')

    c.execute('''INSERT INTO logs(soil, temp, hum, light, rain, water_level, pump_state)
                 VALUES (?, ?, ?, ?, ?, ?, ?)''',
              (data.soil, data.temp, data.hum, data.light,
               data.rain, data.water_level, pump_state))

    conn.commit()
    conn.close()


# ---------------------------------------------------------
# MAIN SENSOR API – ESP32 POST DATA HERE
# ---------------------------------------------------------
@app.post("/sensor_data")
def receive_data(data: SensorInput):
    features = [[data.soil, data.temp, data.hum, data.light, data.rain, data.water_level]]

    pump_pred = int(model.predict(features)[0])

    log_to_db(data, pump_pred)

    return {
        "pump": pump_pred,
        "message": "Data received and logged successfully"
    }


# ---------------------------------------------------------
# LOG API – CHECK DATABASE FROM BROWSER
# ---------------------------------------------------------

# Get latest log record
@app.get("/logs/latest")
def get_latest_log():
    conn = sqlite3.connect("sensor_logs.db")
    c = conn.cursor()
    c.execute("SELECT * FROM logs ORDER BY timestamp DESC LIMIT 1")
    row = c.fetchone()
    conn.close()

    if not row:
        return {"error": "Database is empty"}

    return {
        "timestamp": row[0],
        "soil": row[1],
        "temp": row[2],
        "hum": row[3],
        "light": row[4],
        "rain": row[5],
        "water_level": row[6],
        "pump_state": row[7]
    }


# Get multiple logs
@app.get("/logs")
def get_logs(limit: int = 50):
    conn = sqlite3.connect("sensor_logs.db")
    c = conn.cursor()
    c.execute("SELECT * FROM logs ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()

    return {
        "count": len(rows),
        "data": [
            {
                "timestamp": r[0],
                "soil": r[1],
                "temp": r[2],
                "hum": r[3],
                "light": r[4],
                "rain": r[5],
                "water_level": r[6],
                "pump_state": r[7]
            }
            for r in rows
        ]
    }


# Count rows in database
@app.get("/logs/count")
def count_logs():
    conn = sqlite3.connect("sensor_logs.db")
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM logs")
    total = c.fetchone()[0]

    conn.close()
    return {"total_logs": total}


# Clear all logs (optional)
@app.delete("/logs/clear")
def clear_logs():
    conn = sqlite3.connect("sensor_logs.db")
    c = conn.cursor()

    c.execute("DELETE FROM logs")
    conn.commit()
    conn.close()

    return {"status": "OK", "message": "Database cleared"}


# ---------------------------------------------------------
# ROOT ENDPOINT
# ---------------------------------------------------------
@app.get("/")
def root():
    return {"status": "running", "message": "Smart irrigation API server"}