"""Evalue le modele entraine et genere un rapport de performance."""

import os
from datetime import datetime

import joblib
from sklearn.datasets import load_iris
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

RANDOM_STATE = 42
MODEL_PATH = "model.joblib"
REPORTS_DIR = "reports"
REPORT_PATH = os.path.join(REPORTS_DIR, "report.txt")
HISTORY_PATH = os.path.join(REPORTS_DIR, "history.csv")


def main():
    data = load_iris()
    X, y = data.data, data.target

    # Meme split que train.py pour reevaluer sur le jeu de test dedie
    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE
    )

    model = joblib.load(MODEL_PATH)
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    print(f"Accuracy = {accuracy:.2f}")

    os.makedirs(REPORTS_DIR, exist_ok=True)

    with open(REPORT_PATH, "w") as f:
        f.write(f"Accuracy = {accuracy:.2f}\n")

    history_exists = os.path.exists(HISTORY_PATH)
    with open(HISTORY_PATH, "a") as f:
        if not history_exists:
            f.write("timestamp,accuracy\n")
        f.write(f"{datetime.now().isoformat()},{accuracy:.4f}\n")


if __name__ == "__main__":
    main()
