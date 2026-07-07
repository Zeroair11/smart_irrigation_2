import pandas as pd
import numpy as np

# Số dòng dữ liệu
N = 10000

np.random.seed(42)

soil = np.random.randint(0, 4096, N)
temp = np.random.uniform(15, 40, N)          # 15–40°C
hum = np.random.uniform(20, 90, N)           # 20–90%
light = np.random.randint(0, 65536, N)       # lux
rain = np.random.randint(0, 2, N)            # 0 hoặc 1
water_level = np.random.randint(0, 4096, N)  # mực nước

# Rule đơn giản cho pump_state
pump_state = np.where((soil < 2000) & (water_level > 1000) & (rain == 0), 1, 0)

# Tạo DataFrame
df = pd.DataFrame({
    "soil": soil,
    "temp": temp,
    "hum": hum,
    "light": light,
    "rain": rain,
    "water_level": water_level,
    "pump_state": pump_state
})

# Lưu ra CSV
df.to_csv("sensor_logs.csv", index=False)
print("Dataset 'sensor_logs.csv' đã được tạo.")
