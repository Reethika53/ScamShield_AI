from pathlib import Path
from functools import lru_cache
import joblib


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "ml" / "fraud_model.joblib"


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "ML model not found. Run python -m ml.train_model first."
        )

    return joblib.load(MODEL_PATH)


def analyze_with_ml(content):
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Content cannot be empty")

    model = load_model()

    # Predict message classification
    prediction = int(model.predict([content])[0])

    # Calculate estimated fraud probability
    probabilities = model.predict_proba([content])[0]

    fraud_index = list(model.classes_).index(1)
    fraud_probability = float(probabilities[fraud_index])

    risk_score = round(fraud_probability * 100)

    if risk_score >= 75:
        risk_level = "Critical"
    elif risk_score >= 50:
        risk_level = "High"
    elif risk_score >= 25:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "prediction": prediction,
        "classification": (
            "Potential Fraud"
            if prediction == 1
            else "Potentially Legitimate"
        ),
        "fraud_probability": round(fraud_probability, 4),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "analysis_method": "Machine Learning Detection",
        "model": "TF-IDF + Logistic Regression"
    }