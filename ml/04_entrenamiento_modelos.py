
from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report
)

# Rutas
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "hotel_bookings_prepared.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Cargar datos
df = pd.read_csv(DATA_PATH)

# Separar variable objetivo y variables predictoras
y = df["is_canceled"].astype(int)

# Excluir variables que no deben utilizarse para predecir
columnas_excluir = [
    "is_canceled",
    "assigned_room_type",
    "booking_changes"
]

X = df.drop(columns=columnas_excluir, errors="ignore")

# Identificar variables numéricas y categóricas
numeric_features = X.select_dtypes(include=["number"]).columns.tolist()
categorical_features = X.select_dtypes(exclude=["number"]).columns.tolist()

# Preparar variables numéricas
numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# Preparar variables categóricas
categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore"))
])

# Unir transformaciones
preprocessor = ColumnTransformer(transformers=[
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features)
])

# Dividir datos: 80% entrenamiento y 20% prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Definir modelos
models = {
    "regresion_logistica": LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ),
    "random_forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=20,
        min_samples_split=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
}

results = []

# Entrenar y evaluar
for name, classifier in models.items():

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])

    print(f"\nEntrenando: {name}...")

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "modelo": name,
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions, zero_division=0),
        "f1": f1_score(y_test, predictions, zero_division=0),
        "roc_auc": roc_auc_score(y_test, probabilities)
    }

    results.append(metrics)

    # Guardar modelo entrenado
    model_path = MODEL_DIR / f"{name}.joblib"
    joblib.dump(pipeline, model_path)

    print("\nResultados:")
    for metric, value in metrics.items():
        if metric != "modelo":
            print(f"{metric}: {value:.4f}")

    print("\nInforme de clasificación:")
    print(classification_report(y_test, predictions, zero_division=0))

# Guardar comparación de modelos
results_df = pd.DataFrame(results)
results_df.to_csv(MODEL_DIR / "comparacion_modelos.csv", index=False)

print("\n========== COMPARACIÓN FINAL ==========")
print(results_df.to_string(index=False))

print("\nModelos guardados en:", MODEL_DIR)
