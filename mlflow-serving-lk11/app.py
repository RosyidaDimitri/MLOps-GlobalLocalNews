
import os
import json
import logging
import threading
import time

from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd
import mlflow.sklearn

from fastapi import FastAPI, HTTPException
from prometheus_client import (
    Counter,
    Gauge,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST
)
from starlette.responses import Response

from drift_detector import evaluate_drift, MIN_SAMPLES


# ============================================================
# 1. CONFIGURATION
# ============================================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = os.getenv(
    "MODEL_PATH",
    str(BASE_DIR.parent / "mlflow-dockerfile-lk10" / "model_dir")
)

BASELINE_PATH = os.getenv(
    "BASELINE_PATH",
    str(BASE_DIR / "baseline.json")
)

FEATURES = [
    "global_growth",
    "indonesia_growth",
    "global_indonesia_ratio",
    "topic"
]

NUMERIC_FEATURES = [
    "global_growth",
    "indonesia_growth",
    "global_indonesia_ratio"
]

DRIFT_WINDOW_SIZE = 5000

STATUS_VALUES = {
    "low": 0,
    "moderate": 1,
    "high": 2
}


# ============================================================
# 2. LOAD MODEL AND BASELINE
# ============================================================

logger.info("Loading LK-10 model from: %s", MODEL_PATH)

model = mlflow.sklearn.load_model(MODEL_PATH)

logger.info("LK-10 model loaded successfully")

if not Path(BASELINE_PATH).exists():
    raise FileNotFoundError(
        f"Baseline not found: {BASELINE_PATH}"
    )

with open(BASELINE_PATH, "r", encoding="utf-8") as file:
    baseline = json.load(file)

logger.info("LK-06 baseline loaded successfully")


# ============================================================
# 3. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="GlobalLocalNews LK-11 Monitoring API",
    description="ML inference and operational monitoring",
    version="1.0.0"
)


# ============================================================
# 4. PROMETHEUS METRICS
# ============================================================

REQUEST_COUNTER = Counter(
    "inference_requests_total",
    "Total number of inference requests"
)

ERROR_COUNTER = Counter(
    "inference_errors_total",
    "Total number of failed inference requests"
)

LATENCY_HISTOGRAM = Histogram(
    "inference_latency_seconds",
    "Inference request latency in seconds",
    buckets=(
        0.005, 0.01, 0.025, 0.05, 0.1,
        0.25, 0.5, 1.0, 2.5, 5.0
    )
)

PREDICTION_COUNTER = Counter(
    "inference_predictions_total",
    "Total number of predictions",
    ["prediction"]
)

DRIFT_PSI_GAUGE = Gauge(
    "data_drift_psi",
    "Population Stability Index by feature",
    ["feature"]
)

DRIFT_STATUS_GAUGE = Gauge(
    "data_drift_status",
    "Drift status: 0=low, 1=moderate, 2=high",
    ["feature"]
)

MISSING_RATE_GAUGE = Gauge(
    "feature_missing_rate",
    "Current missing value rate by feature",
    ["feature"]
)

DRIFT_SAMPLES_GAUGE = Gauge(
    "data_drift_samples",
    "Number of observations in drift window"
)

DRIFT_EVALUATED_GAUGE = Gauge(
    "data_drift_evaluated",
    "Drift evaluation status: 0=not evaluated, 1=evaluated"
)


# ============================================================
# 5. INFERENCE DATA WINDOW AND LOCKS
# ============================================================

inference_window = deque(maxlen=DRIFT_WINDOW_SIZE)

window_lock = threading.Lock()
drift_lock = threading.Lock()


# ============================================================
# 6. DRIFT MONITORING
# ============================================================

def update_drift_metrics():

    # Mencegah dua evaluasi drift berjalan bersamaan.
    with drift_lock:

        # Ambil snapshot buffer dengan aman.
        with window_lock:
            snapshot = list(inference_window)

        sample_count = len(snapshot)

        DRIFT_SAMPLES_GAUGE.set(sample_count)

        # Belum cukup observasi untuk evaluasi.
        if sample_count < MIN_SAMPLES:
            DRIFT_EVALUATED_GAUGE.set(0)

            logger.info(
                "Drift not evaluated: %s/%s samples",
                sample_count,
                MIN_SAMPLES
            )
            return

        current_data = pd.DataFrame(
            snapshot,
            columns=FEATURES
        )

        result = evaluate_drift(
            current_data,
            baseline
        )

        if not result.get("evaluated"):
            DRIFT_EVALUATED_GAUGE.set(0)
            return

        # Numerical features
        for feature, values in result["numeric_features"].items():

            psi = values["psi"]

            if psi is not None:
                DRIFT_PSI_GAUGE.labels(
                    feature=feature
                ).set(psi)

            DRIFT_STATUS_GAUGE.labels(
                feature=feature
            ).set(
                STATUS_VALUES[values["status"]]
            )

            MISSING_RATE_GAUGE.labels(
                feature=feature
            ).set(
                values["current_missing_rate"]
            )

        # Categorical feature: topic
        topic_result = result["topic"]

        if topic_result:

            DRIFT_PSI_GAUGE.labels(
                feature="topic"
            ).set(
                topic_result["psi"]
            )

            DRIFT_STATUS_GAUGE.labels(
                feature="topic"
            ).set(
                STATUS_VALUES[topic_result["status"]]
            )

            MISSING_RATE_GAUGE.labels(
                feature="topic"
            ).set(
                topic_result["current_missing_rate"]
            )

        # Overall drift status
        DRIFT_STATUS_GAUGE.labels(
            feature="overall"
        ).set(
            STATUS_VALUES[result["overall_status"]]
        )

        DRIFT_EVALUATED_GAUGE.set(1)

        logger.info(
            "Drift monitoring updated: %s, samples=%s",
            result["overall_status"],
            sample_count
        )


# ============================================================
# 7. INPUT VALIDATION
# ============================================================

def validate_input(payload):

    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=400,
            detail="Request body must be an object"
        )

    if "dataframe_split" not in payload:
        raise HTTPException(
            status_code=400,
            detail="Missing dataframe_split"
        )

    split_data = payload["dataframe_split"]

    if not isinstance(split_data, dict):
        raise HTTPException(
            status_code=400,
            detail="dataframe_split must be an object"
        )

    columns = split_data.get("columns")
    rows = split_data.get("data")

    if not isinstance(columns, list) or not isinstance(rows, list):
        raise HTTPException(
            status_code=400,
            detail="Invalid dataframe_split structure"
        )

    if not all(isinstance(column, str) for column in columns):
        raise HTTPException(
            status_code=400,
            detail="All column names must be strings"
        )

    if len(columns) != len(set(columns)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate column names are not allowed"
        )

    if set(columns) != set(FEATURES) or len(columns) != len(FEATURES):
        raise HTTPException(
            status_code=400,
            detail="Columns must match the required model features"
        )

    if not rows:
        raise HTTPException(
            status_code=400,
            detail="Inference data is empty"
        )

    validated_rows = []

    for row in rows:

        if not isinstance(row, list) or len(row) != len(columns):
            raise HTTPException(
                status_code=400,
                detail="Invalid row structure"
            )

        record = dict(zip(columns, row))

        for feature in NUMERIC_FEATURES:

            value = record[feature]

            if value is None:
                continue

            if isinstance(value, bool):
                raise HTTPException(
                    status_code=400,
                    detail=f"{feature} must be numeric"
                )

            if not isinstance(value, (int, float)):
                raise HTTPException(
                    status_code=400,
                    detail=f"{feature} must be numeric"
                )

            if not np.isfinite(value):
                raise HTTPException(
                    status_code=400,
                    detail=f"{feature} must be finite"
                )

        topic = record["topic"]

        if topic is not None and not isinstance(topic, str):
            raise HTTPException(
                status_code=400,
                detail="topic must be a string or null"
            )

        validated_rows.append(record)

    dataframe = pd.DataFrame(
        validated_rows,
        columns=FEATURES
    )

    return dataframe


# ============================================================
# 8. HEALTH CHECK
# ============================================================

@app.get("/ping")
def ping():

    return {
        "status": "healthy",
        "model": "GlobalLocalNewsModel",
        "version": "3"
    }


# ============================================================
# 9. INFERENCE ENDPOINT
# ============================================================

@app.post("/invocations")
def invocations(payload: dict):

    REQUEST_COUNTER.inc()

    start_time = time.perf_counter()

    try:

        dataframe = validate_input(payload)

        # Model prediction
        predictions = model.predict(dataframe)

        # Only successful inference enters drift buffer.
        records = dataframe.to_dict(
            orient="records"
        )

        with window_lock:
            inference_window.extend(records)

        # Prediction metrics
        for prediction in predictions:

            PREDICTION_COUNTER.labels(
                prediction=str(prediction)
            ).inc()

        # Update drift metrics
        update_drift_metrics()

        return {
            "predictions": predictions.tolist()
        }

    except HTTPException:
        ERROR_COUNTER.inc()
        raise

    except Exception:

        ERROR_COUNTER.inc()

        logger.exception(
            "Inference request failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal inference error"
        )

    finally:

        elapsed = time.perf_counter() - start_time

        LATENCY_HISTOGRAM.observe(elapsed)


# ============================================================
# 10. PROMETHEUS METRICS ENDPOINT
# ============================================================

@app.get("/metrics")
def metrics():

    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
