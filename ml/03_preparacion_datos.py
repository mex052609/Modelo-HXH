
from pathlib import Path
import pandas as pd

# Rutas
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "hotel_bookings.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Cargar dataset
df = pd.read_csv(DATA_PATH)

print("DATOS ORIGINALES:", df.shape)

# Eliminar duplicados
df = df.drop_duplicates()

# Eliminar variables que revelan el resultado final
columnas_eliminar = [
    "reservation_status",
    "reservation_status_date"
]

df = df.drop(columns=columnas_eliminar, errors="ignore")

# Eliminar identificadores con muchos valores únicos
columnas_eliminar = ["agent", "company"]
df = df.drop(columns=columnas_eliminar, errors="ignore")

# Tratar valores ausentes
if "country" in df.columns:
    df["country"] = df["country"].fillna("Unknown")

if "children" in df.columns:
    df["children"] = df["children"].fillna(0)

# Guardar dataset preparado
output_path = OUTPUT_DIR / "hotel_bookings_prepared.csv"
df.to_csv(output_path, index=False)

print("\nDATOS PREPARADOS:", df.shape)
print("\nValores nulos restantes:")
print(df.isnull().sum().sort_values(ascending=False).head(10))

print(f"\nDataset preparado guardado en: {output_path}")