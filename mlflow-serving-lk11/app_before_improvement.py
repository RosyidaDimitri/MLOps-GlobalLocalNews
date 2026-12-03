
import os
import logging
import threading
import time

from collections import deque
from pathlib import Path

import mlflow.sklearn
import pandas as pd

from fastapi import FastAPI, HTTPException
from prometheus_client import (
    Counter,
    Gauge,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST
)
from starlette.responses import Response

from drift_detector import evaluate_drift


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

import json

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
        0.005,
        0.01,
        0.025,
        0.05,
        0.1,
        0.25,
        0.5,
        1.0,
        2.5,
        5.0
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


# ============================================================
# 5. INFERENCE DATA WINDOW
# ============================================================

inference_window = deque(maxlen=DRIFT_WINDOW_SIZE)

window_lock = threading.Lock()


# ============================================================
# 6. DRIFT MONITORING
# ============================================================

def update_drift_metrics():

    with window_lock:
        if len(inference_window) < 20:
            return

        snapshot = list(inference_window)

    current_data = pd.DataFrame(
        snapshot,
        columns=FEATURES
    )

    result = evaluate_drift(
        current_data,
        baseline
    )

    if not result.get("evaluated"):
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

    # Categorical feature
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

    # Overall drift status
    DRIFT_STATUS_GAUGE.labels(
        feature="overall"
    ).set(
        STATUS_VALUES[result["overall_status"]]
    )

    logger.info(
        "Drift monitoring updated: %s",
        result["overall_status"]
    )


# ============================================================
# 7. HEALTH CHECK
# ============================================================

@app.get("/ping")
def ping():

    return {
        "status": "healthy",
        "model": "GlobalLocalNewsModel",
        "version": "3"
    }


# ============================================================
# 8. INFERENCE ENDPOINT
# ============================================================

@app.post("/invocations")
def invocations(payload: dict):

    REQUEST_COUNTER.inc()

    start_time = time.perf_counter()

    try:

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

        if not all(feature in columns for feature in FEATURES):
            raise HTTPException(
                status_code=400,
                detail="Required model features are missing"
            )

        if len(rows) == 0:
            raise HTTPException(
                status_code=400,
                detail="Inference data is empty"
            )

        if any(
            not isinstance(row, list) or len(row) != len(columns)
            for row in rows
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid row structure"
            )

        dataframe = pd.DataFrame(
            rows,
            columns=columns
        )

        dataframe = dataframe[FEATURES]

        # Model prediction
        predictions = model.predict(dataframe)

        # Record successful inference data
        records = dataframe.to_dict(orient="records")

        with window_lock:
            inference_window.extend(records)

        # Update prediction metrics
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
# 9. PROMETHEUS METRICS ENDPOINT
# ============================================================

@app.get("/metrics")
def metrics():

    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
