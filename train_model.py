import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

# Load dữ liệu từ CSV xuất từ database
df = pd.read_csv("sensor_logs.csv")

# Chọn feature và label
X = df[['soil', 'temp', 'hum', 'light', 'rain', 'water_level']]
y = df['pump_state']

# Chia tập train/test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Khởi tạo mô hình
model = RandomForestClassifier(n_estimators=100, random_state=42)

# Train
model.fit(X_train, y_train)

# Dự đoán trên tập test
y_pred = model.predict(X_test)

# Tính Accuracy
accuracy = accuracy_score(y_test, y_pred)
print("=== Accuracy ===")
print(accuracy)

# Classification report
print("\n=== Classification Report ===")
print(classification_report(y_test, y_pred))

# Confusion matrix
print("\n=== Confusion Matrix ===")
print(confusion_matrix(y_test, y_pred))

# In ra một vài dự đoán thử (sample predictions)
print("\n=== Sample Predictions (5 rows) ===")
sample = X_test.head(5)
print("Input:")
print(sample)
print("Predicted pump_state:", model.predict(sample.values))
print("Actual pump_state:   ", y_test.head(5).values)

# Lưu model
joblib.dump(model, "ml_model.pkl")
print("\nModel saved to ml_model.pkl")
