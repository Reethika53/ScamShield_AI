from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "datasets" / "fraud_dataset.csv"
MODEL_PATH = BASE_DIR / "ml" / "fraud_model.joblib"


def train_model():
    # Load dataset
    df = pd.read_csv(DATASET_PATH)

    X = df["text"]
    y = df["label"]

    # Split dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    # Create machine learning pipeline
    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_features=5000
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        )
    ])

    # Train model
    model.fit(X_train, y_train)

    # Evaluate model
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\nScamShield AI - ML Training")
    print("----------------------------")
    print("Total records:", len(df))
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print(f"Accuracy: {accuracy * 100:.2f}%")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        target_names=["Legitimate", "Fraud"],
        zero_division=0
    ))

    # Save the trained model
    joblib.dump(model, MODEL_PATH)

    print("\nModel trained successfully!")
    print("Model saved at:", MODEL_PATH)


if __name__ == "__main__":
    train_model()