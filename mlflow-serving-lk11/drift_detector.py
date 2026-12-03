
import numpy as np
import pandas as pd


MIN_SAMPLES = 20
PSI_EPSILON = 1e-6


def calculate_psi(expected, actual):
    """
    Menghitung Population Stability Index (PSI).
    Smoothing mencegah logaritma nol.
    """
    expected = np.asarray(expected, dtype=float)
    actual = np.asarray(actual, dtype=float)

    expected = expected + PSI_EPSILON
    actual = actual + PSI_EPSILON

    expected = expected / expected.sum()
    actual = actual / actual.sum()

    psi = np.sum(
        (actual - expected) * np.log(actual / expected)
    )

    return float(psi)


def interpret_psi(psi):
    if psi < 0.10:
        return "low"
    elif psi < 0.25:
        return "moderate"
    else:
        return "high"


def interpret_missing_rate(delta):
    if delta >= 0.20:
        return "high"
    elif delta >= 0.10:
        return "moderate"
    else:
        return "low"


def evaluate_drift(data, baseline, min_samples=MIN_SAMPLES):
    """
    Membandingkan data inference dengan baseline LK-06.

    Menghasilkan:
    - PSI fitur numerik
    - Missing rate fitur numerik
    - PSI topic
    - Missing rate topic
    - Overall drift status
    """

    if len(data) < min_samples:
        return {
            "evaluated": False,
            "reason": "Insufficient observations",
            "samples": int(len(data)),
            "minimum_samples": int(min_samples)
        }

    results = {
        "evaluated": True,
        "samples": int(len(data)),
        "numeric_features": {},
        "topic": {},
        "overall_status": "low"
    }

    statuses = []

    # ============================================
    # NUMERICAL FEATURES
    # ============================================

    for feature, reference in baseline["numeric_features"].items():

        if feature not in data.columns:
            continue

        current_values = pd.to_numeric(
            data[feature],
            errors="coerce"
        )

        current_missing_rate = float(
            current_values.isna().mean()
        )

        baseline_missing_rate = float(
            reference["missing_rate"]
        )

        valid_values = current_values.dropna().to_numpy(
            dtype=float
        )

        if len(valid_values) == 0:
            psi = None
            psi_status = "high"
        else:
            edges = (
                [-np.inf]
                + reference["bin_edges"]
                + [np.inf]
            )

            counts, _ = np.histogram(
                valid_values,
                bins=edges
            )

            current_percentages = (
                counts / len(valid_values)
            )

            psi = calculate_psi(
                reference["bin_percentages"],
                current_percentages
            )

            psi_status = interpret_psi(psi)

        missing_delta = abs(
            current_missing_rate - baseline_missing_rate
        )

        missing_status = interpret_missing_rate(
            missing_delta
        )

        if "high" in [psi_status, missing_status]:
            feature_status = "high"
        elif "moderate" in [psi_status, missing_status]:
            feature_status = "moderate"
        else:
            feature_status = "low"

        results["numeric_features"][feature] = {
            "psi": psi,
            "psi_status": psi_status,
            "baseline_missing_rate": baseline_missing_rate,
            "current_missing_rate": current_missing_rate,
            "missing_rate_delta": missing_delta,
            "missing_status": missing_status,
            "status": feature_status
        }

        statuses.append(feature_status)

    # ============================================
    # CATEGORICAL FEATURE: TOPIC
    # ============================================

    if "topic" in data.columns:

        baseline_topics = baseline["topic_distribution"]

        current_topics = data["topic"]

        topic_missing_rate = float(
            current_topics.isna().mean()
        )

        current_topics = (
            current_topics
            .fillna("__MISSING__")
            .astype(str)
        )

        categories = list(baseline_topics.keys())

        categories.extend([
            "__MISSING__",
            "__UNKNOWN__"
        ])

        expected = [
            baseline_topics.get(category, 0.0)
            for category in categories
        ]

        actual_counts = []

        for category in categories:

            if category == "__UNKNOWN__":
                count = sum(
                    1
                    for value in current_topics
                    if value not in baseline_topics
                    and value != "__MISSING__"
                )

            else:
                count = int(
                    (current_topics == category).sum()
                )

            actual_counts.append(count)

        actual = np.asarray(
            actual_counts,
            dtype=float
        )

        actual = actual / actual.sum()

        topic_psi = calculate_psi(
            expected,
            actual
        )

        topic_psi_status = interpret_psi(
            topic_psi
        )

        baseline_topic_missing_rate = 0.0

        missing_delta = abs(
            topic_missing_rate - baseline_topic_missing_rate
        )

        missing_status = interpret_missing_rate(
            missing_delta
        )

        if "high" in [topic_psi_status, missing_status]:
            topic_status = "high"
        elif "moderate" in [topic_psi_status, missing_status]:
            topic_status = "moderate"
        else:
            topic_status = "low"

        results["topic"] = {
            "psi": topic_psi,
            "psi_status": topic_psi_status,
            "baseline_missing_rate": baseline_topic_missing_rate,
            "current_missing_rate": topic_missing_rate,
            "missing_rate_delta": missing_delta,
            "missing_status": missing_status,
            "status": topic_status
        }

        statuses.append(topic_status)

    # ============================================
    # OVERALL STATUS
    # ============================================

    if "high" in statuses:
        results["overall_status"] = "high"

    elif "moderate" in statuses:
        results["overall_status"] = "moderate"

    else:
        results["overall_status"] = "low"

    return results
