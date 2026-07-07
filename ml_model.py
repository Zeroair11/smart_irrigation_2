import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib

def train_model():
    df = pd.read_csv("data.csv")

    X = df[["temperature", "humidity", "light"]]
    y = df["soil_moisture"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(n_estimators=200)
    model.fit(X_train, y_train)

    joblib.dump(model, "model.pkl")

    print("Training completed. Saved as model.pkl")

def load_model():
    return joblib.load("model.pkl")
