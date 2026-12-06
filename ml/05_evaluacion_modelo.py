
from pathlib import Path

import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, roc_curve, auc

# Rutas
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "hotel_bookings_prepared.csv"
MODEL_PATH = BASE_DIR / "models" / "random_forest.joblib"
OUTPUT_DIR = BASE_DIR / "docs" / "graficos"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Cargar datos y modelo
df = pd.read_csv(DATA_PATH)
model = joblib.load(MODEL_PATH)

# Separar variables
y = df["is_canceled"].astype(int)

columnas_excluir = [
    "is_canceled",
    "assigned_room_type",
    "booking_changes"
]

X = df.drop(columns=columnas_excluir, errors="ignore")

# Repetir exactamente la misma división del entrenamiento
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Predecir
predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:, 1]

# MATRIZ DE CONFUSIÓN
cm = confusion_matrix(y_test, predictions)

plt.figure(figsize=(7, 5))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["No cancelada", "Cancelada"],
    yticklabels=["No cancelada", "Cancelada"]
)

plt.title("Matriz de confusión - Random Forest")
plt.xlabel("Predicción del modelo")
plt.ylabel("Valor real")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "04_matriz_confusion.png")
plt.close()

# CURVA ROC
fpr, tpr, thresholds = roc_curve(y_test, probabilities)
roc_auc = auc(fpr, tpr)

plt.figure(figsize=(7, 5))
plt.plot(fpr, tpr, label=f"Random Forest (AUC = {roc_auc:.3f})")
plt.plot([0, 1], [0, 1], linestyle="--")

plt.title("Curva ROC - Random Forest")
plt.xlabel("Tasa de falsos positivos")
plt.ylabel("Tasa de verdaderos positivos")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "05_curva_roc.png")
plt.close()

print("Evaluación completada.")
print("\nMatriz de confusión:")
print(cm)
print(f"\nROC-AUC: {roc_auc:.4f}")
print("\nGráficos guardados en:", OUTPUT_DIR)
