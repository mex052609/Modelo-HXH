
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Rutas
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "hotel_bookings.csv"
OUTPUT_DIR = BASE_DIR / "docs" / "graficos"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Cargar datos
df = pd.read_csv(DATA_PATH)

sns.set_theme(style="whitegrid")

# GRÁFICO 1: Distribución de cancelaciones
plt.figure(figsize=(8, 5))

sns.countplot(data=df, x="is_canceled")

plt.title("Distribución de reservas")
plt.xlabel("Cancelación (0 = No, 1 = Sí)")
plt.ylabel("Número de reservas")

plt.savefig(OUTPUT_DIR / "01_cancelaciones.png", bbox_inches="tight")
plt.close()

# GRÁFICO 2: Cancelaciones por tipo de hotel
cancelaciones_hotel = (
    df.groupby("hotel")["is_canceled"]
    .mean()
    .mul(100)
    .reset_index()
)

plt.figure(figsize=(8, 5))

sns.barplot(
    data=cancelaciones_hotel,
    x="hotel",
    y="is_canceled"
)

plt.title("Porcentaje de cancelaciones por hotel")
plt.xlabel("Tipo de hotel")
plt.ylabel("Cancelaciones (%)")

plt.savefig(OUTPUT_DIR / "02_cancelaciones_hotel.png", bbox_inches="tight")
plt.close()

# GRÁFICO 3: Antelación de la reserva y cancelaciones
plt.figure(figsize=(9, 5))

sns.boxplot(
    data=df,
    x="is_canceled",
    y="lead_time"
)

plt.title("Antelación de reserva según cancelación")
plt.xlabel("Cancelación (0 = No, 1 = Sí)")
plt.ylabel("Días de antelación")

plt.savefig(OUTPUT_DIR / "03_antelacion_cancelacion.png", bbox_inches="tight")
plt.close()

print("Análisis visual completado.")
print(f"Gráficos guardados en: {OUTPUT_DIR}")
