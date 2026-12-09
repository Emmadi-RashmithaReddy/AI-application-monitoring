import pytest

from ml.anomaly_detection import predict_reading
from ml.model_training import make_normal_training_data, train_model


@pytest.fixture(scope="module")
def bundle():
    """Train a small model in memory, so the tests never touch the database."""
    return train_model(make_normal_training_data())


def test_normal_reading_is_normal(bundle):
    reading = {"cpu_percent": 40, "memory_percent": 50,
               "api_response_time_ms": 200, "error_rate": 1}
    assert predict_reading(reading, bundle)["status"] == "normal"


def test_abnormal_reading_is_anomaly(bundle):
    reading = {"cpu_percent": 96, "memory_percent": 92,
               "api_response_time_ms": 3500, "error_rate": 15}
    assert predict_reading(reading, bundle)["status"] == "anomaly"


def test_missing_value_is_filled_with_median(bundle):
    reading = {"cpu_percent": 45, "memory_percent": None,
               "api_response_time_ms": 210, "error_rate": 1.2}
    result = predict_reading(reading, bundle)
    assert result["used_values"]["memory_percent"] == bundle["medians"]["memory_percent"]