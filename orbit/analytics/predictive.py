from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


CATEGORICAL_FEATURES = [
    "first_activity",
    "first_lifecycle_status",
    "product_at_first_event",
    "impact_at_first_event",
]
NUMERIC_FEATURES = ["first_event_month", "first_event_weekday", "first_event_hour"]


def build_early_case_dataset(
    frame: pd.DataFrame,
    case_col: str,
    activity_col: str,
    time_col: str,
    threshold_hours: float = 144.0,
    min_events: int = 2,
) -> pd.DataFrame:
    """Create one row per eligible case using first-event features only.

    Target is observed first-to-last trace span >= threshold_hours. It is not
    confirmed resolution time: incomplete traces may be right-censored.
    Product/impact/status values are taken only from the first recorded event.
    """
    required = [case_col, activity_col, time_col]
    missing = [c for c in required if c not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if threshold_hours <= 0 or min_events < 2:
        raise ValueError("threshold_hours must be positive and min_events at least 2")

    extras = [
        c for c in ["lifecycle:transition", "product", "impact"]
        if c in frame.columns and c not in required
    ]
    work = frame[list(dict.fromkeys(required + extras))].copy()
    work["_orbit_time"] = pd.to_datetime(work[time_col], errors="coerce", utc=True)
    work = work.dropna(subset=[case_col, activity_col, "_orbit_time"])
    work = work.sort_values([case_col, "_orbit_time"], kind="stable")

    rows = []
    for case_id, group in work.groupby(case_col, sort=False):
        if len(group) < min_events:
            continue
        first = group.iloc[0]
        first_time = first["_orbit_time"]
        last_time = group["_orbit_time"].iloc[-1]
        elapsed = (last_time - first_time).total_seconds() / 3600
        row = {
            "case_id": case_id,
            "first_event_timestamp": first_time,
            "event_count": int(len(group)),
            "observed_span_hours": float(elapsed),
            "long_observed_span": bool(elapsed >= threshold_hours),
            "first_activity": str(first[activity_col]),
            "first_event_month": int(first_time.month),
            "first_event_weekday": int(first_time.day_of_week),
            "first_event_hour": int(first_time.hour),
        }
        if "lifecycle:transition" in extras:
            value = first["lifecycle:transition"]
            row["first_lifecycle_status"] = str(value) if pd.notna(value) else "Unknown"
        if "product" in extras:
            value = first["product"]
            row["product_at_first_event"] = str(value) if pd.notna(value) else "Unknown"
        if "impact" in extras:
            value = first["impact"]
            row["impact_at_first_event"] = str(value) if pd.notna(value) else "Unknown"
        rows.append(row)

    return pd.DataFrame(rows)


def fit_early_risk_model(
    case_data: pd.DataFrame,
    test_fraction: float = 0.20,
    random_state: int = 42,
):
    """Train a logistic baseline on earlier cases and evaluate on later cases.

    The chronological holdout is based on first-event time. The pipeline is
    fitted only on the earlier partition. No post-first-event attributes,
    final statuses, event counts, or observed durations enter the predictors.
    """
    required = {"first_event_timestamp", "long_observed_span"}
    missing = sorted(required.difference(case_data.columns))
    if missing:
        raise ValueError(f"Missing required model columns: {missing}")
    if not 0.05 <= test_fraction <= 0.5:
        raise ValueError("test_fraction must be between 0.05 and 0.50")

    data = case_data.copy()
    data["first_event_timestamp"] = pd.to_datetime(
        data["first_event_timestamp"], errors="coerce", utc=True
    )
    data = data.dropna(subset=["first_event_timestamp", "long_observed_span"])
    data = data.sort_values("first_event_timestamp", kind="stable").reset_index(drop=True)
    split_at = int(np.floor(len(data) * (1 - test_fraction)))
    if split_at < 20 or len(data) - split_at < 10:
        raise ValueError("Not enough cases for a chronological train/test split")

    train = data.iloc[:split_at].copy()
    test = data.iloc[split_at:].copy()
    y_train = train["long_observed_span"].astype(int)
    y_test = test["long_observed_span"].astype(int)
    if y_train.nunique() < 2:
        raise ValueError("Training partition must contain both target classes")

    categorical = [c for c in CATEGORICAL_FEATURES if c in data.columns]
    numeric = [c for c in NUMERIC_FEATURES if c in data.columns]
    if not categorical and not numeric:
        raise ValueError("No eligible first-event predictors are available")

    transformers = []
    if categorical:
        categorical_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=5)),
        ])
        transformers.append(("categorical", categorical_pipeline, categorical))
    if numeric:
        numeric_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ])
        transformers.append(("numeric", numeric_pipeline, numeric))

    preprocessor = ColumnTransformer(transformers=transformers)
    model = Pipeline([
        ("preprocess", preprocessor),
        ("classifier", LogisticRegression(max_iter=2000, random_state=random_state)),
    ])
    dummy = DummyClassifier(strategy="prior")
    X_train = train[categorical + numeric]
    X_test = test[categorical + numeric]
    model.fit(X_train, y_train)
    dummy.fit(np.zeros((len(y_train), 1)), y_train)

    probabilities = model.predict_proba(X_test)[:, 1]
    baseline_probabilities = dummy.predict_proba(np.zeros((len(y_test), 1)))[:, 1]
    predictions = (probabilities >= 0.5).astype(int)
    baseline_predictions = (baseline_probabilities >= 0.5).astype(int)

    def metric_row(name, y_true, pred, prob):
        both_classes = len(np.unique(y_true)) == 2
        return {
            "model": name,
            "test_cases": int(len(y_true)),
            "positive_rate": float(np.mean(y_true)),
            "roc_auc": float(roc_auc_score(y_true, prob)) if both_classes else np.nan,
            "average_precision": float(average_precision_score(y_true, prob)),
            "balanced_accuracy": float(balanced_accuracy_score(y_true, pred)),
            "precision": float(precision_score(y_true, pred, zero_division=0)),
            "recall": float(recall_score(y_true, pred, zero_division=0)),
            "f1": float(f1_score(y_true, pred, zero_division=0)),
            "brier_score": float(brier_score_loss(y_true, prob)),
        }

    metrics = pd.DataFrame([
        metric_row("Prior baseline", y_test, baseline_predictions, baseline_probabilities),
        metric_row("Logistic regression", y_test, predictions, probabilities),
    ])
    split_info = {
        "train_cases": int(len(train)),
        "test_cases": int(len(test)),
        "train_end": train["first_event_timestamp"].max(),
        "test_start": test["first_event_timestamp"].min(),
        "train_positive_rate": float(y_train.mean()),
        "test_positive_rate": float(y_test.mean()),
        "predictors": categorical + numeric,
    }
    scored = test[["case_id", "first_event_timestamp", "observed_span_hours", "long_observed_span"]].copy()
    scored["risk_score"] = probabilities
    scored["predicted_long_span"] = predictions.astype(bool)
    return model, metrics, split_info, scored
