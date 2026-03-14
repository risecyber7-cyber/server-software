from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "risk_training_data.csv"
MODEL_PATH = ROOT / "models" / "risk_model.joblib"


def train() -> None:
    df = pd.read_csv(DATA_PATH)
    x = df[["status_code", "response_length", "indicator"]]
    y = df["severity"]

    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)

    pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", RandomForestClassifier(n_estimators=120, random_state=42)),
        ]
    )
    pipeline.fit(x_train, y_train)
    score = pipeline.score(x_test, y_test)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Model trained. Validation accuracy: {score:.3f}")


if __name__ == "__main__":
    train()
