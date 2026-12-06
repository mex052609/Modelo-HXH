
from pathlib import Path
import pandas as pd

from predicciones import predecir_cancelacion

# Localizar dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "hotel_bookings_prepared.csv"

# Cargar datos
df = pd.read_csv(DATA_PATH)

# Seleccionar una reserva de ejemplo
reserva = df.iloc[0]

# Preparar los datos para el modelo
columnas_excluir = [
    "is_canceled",
    "assigned_room_type",
    "booking_changes"
]

datos_reserva = reserva.drop(
    labels=columnas_excluir,
    errors="ignore"
).to_dict()

# Realizar predicción
resultado = predecir_cancelacion(datos_reserva)

# Mostrar resultados
print("\n========== PREDICCIÓN DE RESERVA ==========")

print("Probabilidad de cancelación:",
      f"{resultado['probabilidad_cancelacion'] * 100:.2f}%")

print("Nivel de riesgo:", resultado["riesgo"])

print("Predicción:",
      "Cancelación probable" if resultado["prediccion"] == 1
      else "No se prevé cancelación")

print("\nCancelación real en el dataset:", reserva["is_canceled"])

print("\n===========================================")
