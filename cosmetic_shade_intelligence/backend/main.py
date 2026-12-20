import json
import re
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
SOURCE_FILE = "backend/main.py"
METADATA_FILENAME = "metadata.json"
HANDLER_COMPLETED_MESSAGE = "handler completed"
HANDLER_STARTED_MESSAGE = "handler started"
HTTP_OK_STATUS = 200


def _safe_log_value(value: object) -> str:
    """Redact common credential formats before writing values to console logs."""
    message = str(value)
    message = re.sub(
        r"(?i)\b(api[_-]?key|password|token|secret)\b\s*[:=]\s*[\"']?[^\"'\s,;}]+",
        r"\1=[REDACTED]",
        message,
    )
    message = re.sub(r"(?i)\bBearer\s+\S+", "Bearer [REDACTED]", message)
    return message[:300]


def debug_log(
    function: str,
    event: str,
    *,
    status_code: int | None = None,
    error: Exception | str | None = None,
    context: str | None = None,
) -> None:
    parts = ["[BACKEND_DEBUG]", SOURCE_FILE, function, event]
    if status_code is not None:
        parts.append(f"status={status_code}")
    if context:
        parts.append(f"context={_safe_log_value(context)}")
    if error is not None:
        parts.append(f"error={_safe_log_value(error)}")
    print(" | ".join(parts), flush=True)


debug_log("startup", "loading model and data artifacts")

def load_artifact(filename: str):
    path = MODEL_DIR / filename
    if not path.exists():
        debug_log(
            "load_artifact",
            "artifact missing",
            status_code=500,
            context=f"filename={filename}",
        )
        raise RuntimeError(
            f"Missing {path.name}. Train the models in Colab and copy the exported "
            "artifacts into backend/models/."
        )
    debug_log("load_artifact", "loading artifact", context=f"filename={filename}")
    try:
        artifact = joblib.load(path)
    except Exception as exc:
        debug_log(
            "load_artifact",
            "artifact load failed",
            status_code=500,
            error=exc,
            context=f"filename={filename}",
        )
        raise
    debug_log("load_artifact", "artifact loaded", context=f"filename={filename}")
    return artifact

classifier = load_artifact("best_classifier.joblib")
regressor = load_artifact("best_regressor.joblib")

try:
    debug_log("startup", "loading metadata", context=f"filename={METADATA_FILENAME}")
    with open(MODEL_DIR / METADATA_FILENAME, encoding="utf-8") as f:
        metadata = json.load(f)
except Exception as exc:
    debug_log(
        "startup",
        "metadata load failed",
        status_code=500,
        error=exc,
        context=f"filename={METADATA_FILENAME}",
    )
    raise
debug_log("startup", "metadata loaded", context=f"filename={METADATA_FILENAME}")

shade_path = MODEL_DIR / "shade_reference.csv"
try:
    if shade_path.exists():
        debug_log("startup", "loading shade reference", context="filename=shade_reference.csv")
        shade_reference = pd.read_csv(shade_path)
        debug_log(
            "startup",
            "shade reference loaded",
            context=f"rows={len(shade_reference)}",
        )
    else:
        shade_reference = pd.DataFrame()
        debug_log("startup", "shade reference missing; recommendations will be empty")
except Exception as exc:
    debug_log(
        "startup",
        "shade reference load failed",
        status_code=500,
        error=exc,
        context="filename=shade_reference.csv",
    )
    raise

RGB_COLS = metadata["feature_columns"]
CLASS_LABELS = metadata["class_labels"]
debug_log("startup", "model and data artifacts ready", status_code=HTTP_OK_STATUS)

app = FastAPI(
    title="Cosmetic Shade Intelligence API",
    version="1.0.0",
    description="Tabular RGB skin-tone classification and match-confidence regression."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_http_request(request, call_next):
    route = f"{request.method} {request.url.path}"
    debug_log("http_middleware", "request started", context=f"route={route}")
    try:
        response = await call_next(request)
    except Exception as exc:
        endpoint = request.scope.get("endpoint")
        handler = getattr(endpoint, "__name__", "unresolved")
        debug_log(
            f"route:{handler}",
            "request failed",
            status_code=500,
            error=exc,
            context=f"route={route}",
        )
        raise
    endpoint = request.scope.get("endpoint")
    handler = getattr(endpoint, "__name__", "unresolved")
    debug_log(
        f"route:{handler}",
        "request completed",
        status_code=response.status_code,
        context=f"route={route}",
    )
    return response

class RGBInput(BaseModel):
    red: int = Field(ge=0, le=255)
    green: int = Field(ge=0, le=255)
    blue: int = Field(ge=0, le=255)

    def as_array(self):
        return np.array([[self.red, self.green, self.blue]], dtype=float)

@app.get("/health")
def health():
    debug_log("health", HANDLER_COMPLETED_MESSAGE, status_code=HTTP_OK_STATUS)
    return {"status": "ok", "models_loaded": True}

@app.get("/api/v1/metadata")
def get_metadata():
    debug_log("get_metadata", HANDLER_COMPLETED_MESSAGE, status_code=HTTP_OK_STATUS)
    return {
        "features": ["red", "green", "blue"],
        "skin_tone_categories": CLASS_LABELS,
        "regression_target": metadata["regression_target"],
        "regression_target_range_in_training_data": [
            metadata["regression_target_min"],
            metadata["regression_target_max"],
        ],
        "classifier": metadata["best_classifier_name"],
        "regressor": metadata["best_regressor_name"],
    }

def predict_both(payload: RGBInput) -> dict[str, Any]:
    debug_log("predict_both", "prediction started")
    x = payload.as_array()
    try:
        encoded_class = int(classifier.predict(x)[0])
    except Exception as exc:
        debug_log("predict_both", "classifier prediction failed", status_code=500, error=exc)
        raise
    if encoded_class < 0 or encoded_class >= len(CLASS_LABELS):
        debug_log(
            "predict_both",
            "classifier returned unknown class",
            status_code=500,
            context=f"class_index={encoded_class}; known_class_count={len(CLASS_LABELS)}",
        )
        raise HTTPException(status_code=500, detail="Classifier returned an unknown class.")
    try:
        confidence_score = float(regressor.predict(x)[0])
    except Exception as exc:
        debug_log("predict_both", "regressor prediction failed", status_code=500, error=exc)
        raise
    # Confidence is a modelled historical system score, not a calibrated probability.
    confidence_score = float(np.clip(confidence_score, 0, 100))
    result = {
        "classification": {
            "predicted_category": CLASS_LABELS[encoded_class],
            "model": metadata["best_classifier_name"],
        },
        "regression": {
            "predicted_match_confidence": round(confidence_score, 2),
            "interpretation": "Predicted score from the dataset's existing matching system; not a verified probability of a correct shade match.",
            "model": metadata["best_regressor_name"],
        },
    }
    debug_log("predict_both", "prediction completed", status_code=HTTP_OK_STATUS)
    return result

def recommend_shades(payload: RGBInput, limit: int = 3):
    debug_log("recommend_shades", "recommendation lookup started")
    if shade_reference.empty:
        debug_log("recommend_shades", "shade reference is empty", status_code=HTTP_OK_STATUS)
        return []
    ref = shade_reference.copy()
    rgb = ref[RGB_COLS].astype(float).to_numpy()
    query = payload.as_array()[0]
    # Deterministic RGB-distance lookup over historical shade records.
    # This is catalogue retrieval, not another trained ML model.
    distances = np.sqrt(np.sum((rgb - query) ** 2, axis=1))
    ref["_rgb_distance"] = distances
    ref = ref.sort_values("_rgb_distance")

    results = []
    seen = set()
    for _, row in ref.iterrows():
        code = str(row.get("matchResult.shadeCode", ""))
        name = str(row.get("matchResult.shadeName", ""))
        key = code or name
        if not key or key in seen:
            continue
        seen.add(key)
        score = row.get("matchResult.matchConfidence", None)
        results.append({
            "shade_code": code,
            "shade_name": name,
            "category": str(row.get("matchResult.category", "")),
            "undertone": str(row.get("matchResult.undertone", "")),
            "historical_match_confidence": (
                round(float(score), 2) if pd.notna(score) else None
            ),
            "rgb_distance": round(float(row["_rgb_distance"]), 2),
            "note": "Closest historical RGB record; validate the shade under consistent lighting before purchase."
        })
        if len(results) >= limit:
            break
    debug_log(
        "recommend_shades",
        "recommendation lookup completed",
        status_code=HTTP_OK_STATUS,
        context=f"recommendation_count={len(results)}",
    )
    return results

# All prediction routes call predict_both, which may return this HTTP 500.
PREDICTION_ERROR_RESPONSES = {
    500: {"description": "Classifier returned an unknown class."}
}

@app.post("/api/v1/classify", responses=PREDICTION_ERROR_RESPONSES)
def classify(payload: RGBInput):
    debug_log("classify", HANDLER_STARTED_MESSAGE)
    result = predict_both(payload)
    debug_log("classify", HANDLER_COMPLETED_MESSAGE, status_code=HTTP_OK_STATUS)
    return result["classification"]

@app.post("/api/v1/regress", responses=PREDICTION_ERROR_RESPONSES)
def regress(payload: RGBInput):
    debug_log("regress", HANDLER_STARTED_MESSAGE)
    result = predict_both(payload)
    debug_log("regress", HANDLER_COMPLETED_MESSAGE, status_code=HTTP_OK_STATUS)
    return result["regression"]

@app.post("/api/v1/recommend")
def recommend(payload: RGBInput):
    debug_log("recommend", HANDLER_STARTED_MESSAGE)
    result = {"recommendations": recommend_shades(payload)}
    debug_log("recommend", HANDLER_COMPLETED_MESSAGE, status_code=HTTP_OK_STATUS)
    return result

@app.post("/api/v1/analyze", responses=PREDICTION_ERROR_RESPONSES)
def analyze(payload: RGBInput):
    debug_log("analyze", HANDLER_STARTED_MESSAGE)
    result = predict_both(payload)
    result["recommendations"] = recommend_shades(payload)
    result["input_rgb"] = {
        "red": payload.red, "green": payload.green, "blue": payload.blue
    }
    debug_log("analyze", HANDLER_COMPLETED_MESSAGE, status_code=HTTP_OK_STATUS)
    return result
