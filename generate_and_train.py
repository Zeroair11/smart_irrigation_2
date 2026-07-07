import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os

RANDOM_STATE = 42
MODEL_PATH = "irrigation_model.pkl"
CSV_PATH = "irrigation_dataset.csv"

def synthesize(n=20000, random_state=RANDOM_STATE):
    rng = np.random.RandomState(random_state)
    # soil_pct: 0(dry) -100(wet)
    soil = rng.uniform(0, 100, size=n)

    # temperature: 5 - 45 C
    temp = rng.normal(loc=25, scale=7, size=n)
    temp = np.clip(temp, 0, 50)

    # humidity (air): 10 - 100 %
    hum = rng.normal(loc=60, scale=20, size=n)
    hum = np.clip(hum, 0, 100)

    # lux: typical ranges: 0 - 100000 (sunny)
    lux = rng.exponential(scale=20000, size=n)  # skewed distribution
    lux = np.clip(lux, 0, 100000)

    # rain: 0 or 1 (10% chance rain)
    rain = rng.binomial(1, p=0.10, size=n)

    # water_raw: 0-4095 (reservoir level)
    water = rng.uniform(0, 4095, size=n)

    # Create label rules (to mimic human-like decisions), plus noise:
    y = []
    for i in range(n):
        s = soil[i]
        t = temp[i]
        h = hum[i]
        l = lux[i]
        r = rain[i]
        w = water[i]

        # base rule: if soil_pct < 30 -> need water
        score = 0
        if s < 30: score += 2
        elif s < 45: score += 1

        # if hot and dry air -> increase watering need
        if t > 30 and h < 50: score += 1

        # if sunny (high lux) -> increase
        if l > 40000: score += 1
        elif l < 1000: score -= 1

        # if raining -> do not water
        if r == 1:
            score -= 10

        # if reservoir low -> do not water
        if w < 500:
            score -= 5

        # convert to binary decision with noise
        prob = 0.0
        if score >= 2:
            prob = 0.9
        elif score == 1:
            prob = 0.6
        elif score == 0:
            prob = 0.3
        elif score < 0:
            prob = 0.05

        # add randomness
        label = rng.binomial(1, prob)
        y.append(label)

    df = pd.DataFrame({
        "soil_pct": soil,
        "temp": temp,
        "humi": hum,
        "lux": lux,
        "rain": rain,
        "water_raw": water,
        "label": y
    })
    return df

def train_and_save(df, model_path=MODEL_PATH, csv_path=CSV_PATH):
    X = df[["soil_pct","temp","humi","lux","rain","water_raw"]].values
    y = df["label"].values.astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    # basic preprocessing: we will rely on RF so no scaling required
    clf = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=RANDOM_STATE,
        n_jobs=-1
    )
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print("Test accuracy:", acc)
    print(classification_report(y_test, y_pred))

    joblib.dump(clf, model_path)
    print("Saved model to", model_path)

    df.to_csv(csv_path, index=False)
    print("Saved dataset to", csv_path)

if __name__ == "__main__":
    print("Generating synthetic dataset...")
    df = synthesize(10000)
    print("Training model...")
    train_and_save(df)
