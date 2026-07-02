"""Entraine un modele de classification sur le dataset Iris et sauvegarde le modele."""

import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

RANDOM_STATE = 42
MODEL_PATH = "model.joblib"


def main():
    data = load_iris()
    X, y = data.data, data.target

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE
    )

    model = RandomForestClassifier(random_state=RANDOM_STATE)
    model.fit(X_train, y_train)

    joblib.dump(model, MODEL_PATH)
    print(f"Modele entraine et sauvegarde dans {MODEL_PATH}")


if __name__ == "__main__":
    main()
