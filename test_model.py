"""Tests automatiques de sanite sur le modele entraine (etape 'test' de la pipeline)."""

import sys

import joblib
from sklearn.datasets import load_iris

MODEL_PATH = "model.joblib"


def test_model_file_exists():
    import os
    assert os.path.exists(MODEL_PATH), "model.joblib est introuvable"


def test_model_predicts_known_classes():
    model = joblib.load(MODEL_PATH)
    data = load_iris()
    predictions = model.predict(data.data[:5])
    assert set(predictions).issubset(set(data.target)), "Predictions hors du domaine attendu"


def main():
    tests = [test_model_file_exists, test_model_predicts_known_classes]
    for test in tests:
        test()
        print(f"[TEST] {test.__name__} OK")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print(f"[TEST] ECHEC: {e}")
        sys.exit(1)
