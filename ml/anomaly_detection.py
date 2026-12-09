import joblib
import pandas as pd

from backend.database.connection import get_connection, init_db
from backend.database.repository import get_or_create_application
from ml.model_training import FEATURE_COLUMNS, MODEL_PATH


def load_model() -> dict:
    """Load the trained Isolation Forest from disk."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run: python -m ml.model_training")
    return joblib.load(MODEL_PATH)


def predict_reading(reading: dict, bundle: dict | None = None) -> dict:
    """Label one reading as 'normal' or 'anomaly'. Missing values use the training medians."""
    bundle = bundle or load_model()
    row = pd.DataFrame([{name: reading.get(name) for name in FEATURE_COLUMNS}]).astype(float)
    row = row.fillna(pd.Series(bundle["medians"]))
    model = bundle["model"]
    label = model.predict(row[FEATURE_COLUMNS])[0]  # 1 = normal, -1 = anomaly
    score = float(model.decision_function(row[FEATURE_COLUMNS])[0])  # lower = more unusual
    return {
        "status": "anomaly" if label == -1 else "normal",
        "anomaly_score": round(score, 4),
        "used_values": row.iloc[0].to_dict(),
    }


def save_prediction(
    reading: dict,
    result: dict,
    application_name: str = "Local Computer",
    data_source: str = "simulated",
    timestamp: str | None = None,
) -> int:
    """Save one prediction with its timestamp and return its id."""
    init_db()
    application_id = get_or_create_application(application_name)
    connection = get_connection()
    try:
        if timestamp:
            cursor = connection.execute(
                "INSERT INTO anomaly_predictions (application_id, timestamp, cpu_percent, "
                "memory_percent, api_response_time_ms, error_rate, anomaly_score, status, "
                "data_source) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (application_id, timestamp, reading.get("cpu_percent"),
                 reading.get("memory_percent"), reading.get("api_response_time_ms"),
                 reading.get("error_rate"), result["anomaly_score"], result["status"],
                 data_source),
            )
        else:
            cursor = connection.execute(
                "INSERT INTO anomaly_predictions (application_id, cpu_percent, "
                "memory_percent, api_response_time_ms, error_rate, anomaly_score, status, "
                "data_source) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (application_id, reading.get("cpu_percent"),
                 reading.get("memory_percent"), reading.get("api_response_time_ms"),
                 reading.get("error_rate"), result["anomaly_score"], result["status"],
                 data_source),
            )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def detect_and_save(reading: dict, application_name: str = "Local Computer",
                    data_source: str = "simulated") -> dict:
    """Predict, save, and return the result with its database id."""
    result = predict_reading(reading)
    result["prediction_id"] = save_prediction(reading, result, application_name, data_source)
    return result


def get_recent_predictions(limit: int = 10) -> list[dict]:
    init_db()
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM anomaly_predictions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


if __name__ == "__main__":
    examples = {
        "normal reading": {"cpu_percent": 40, "memory_percent": 50,
                           "api_response_time_ms": 200, "error_rate": 1},
        "abnormal reading": {"cpu_percent": 96, "memory_percent": 92,
                             "api_response_time_ms": 3500, "error_rate": 15},
        "missing memory value": {"cpu_percent": 45, "memory_percent": None,
                                 "api_response_time_ms": 210, "error_rate": 1.2},
    }
    for name, reading in examples.items():
        result = detect_and_save(reading)
        print(f"{name:22} -> {result['status']:8} score {result['anomaly_score']}")
    print("Saved predictions:", len(get_recent_predictions(10)))