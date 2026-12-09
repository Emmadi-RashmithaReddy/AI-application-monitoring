import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from backend.config import BASE_DIR

FEATURE_COLUMNS = ["cpu_percent", "memory_percent", "api_response_time_ms", "error_rate"]
MODEL_PATH = BASE_DIR / "data" / "models" / "isolation_forest.joblib"


def make_normal_training_data(rows: int = 500, seed: int = 42) -> pd.DataFrame:
    """SIMULATED healthy readings around typical normal values (not real measurements)."""
    rng = np.random.default_rng(seed)
    data = pd.DataFrame(
        {
            "cpu_percent": rng.normal(40, 8, rows),
            "memory_percent": rng.normal(50, 7, rows),
            "api_response_time_ms": rng.normal(200, 40, rows),
            "error_rate": rng.normal(1, 0.5, rows),
        }
    )
    data["cpu_percent"] = data["cpu_percent"].clip(0, 100)
    data["memory_percent"] = data["memory_percent"].clip(0, 100)
    data["api_response_time_ms"] = data["api_response_time_ms"].clip(lower=1)
    data["error_rate"] = data["error_rate"].clip(0, 100)
    return data


def train_model(training_data: pd.DataFrame) -> dict:
    """Fit an Isolation Forest on normal data and return the model with fill values."""
    features = training_data[FEATURE_COLUMNS]
    medians = features.median()  # used later to fill missing values
    model = IsolationForest(n_estimators=100, contamination=0.01, random_state=42)
    model.fit(features.fillna(medians))
    return {"model": model, "medians": medians.to_dict(), "features": FEATURE_COLUMNS}


def save_model(bundle: dict) -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_PATH)


if __name__ == "__main__":
    training_data = make_normal_training_data()
    save_model(train_model(training_data))
    print("Model saved:", MODEL_PATH)
    print("Trained on", len(training_data), "SIMULATED normal readings")