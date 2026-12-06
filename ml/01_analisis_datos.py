
from pathlib import Path
import pandas as pd

# Localizar la carpeta principal del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "hotel_bookings.csv"

# Comprobar que existe el archivo
if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"No se encuentra el dataset en: {DATA_PATH}"
    )

# Cargar los datos
df = pd.read_csv(DATA_PATH)

print("\n========== ANÁLISIS INICIAL ==========")

# Dimensiones
print("\n1. DIMENSIONES DEL DATASET")
print(f"Filas: {df.shape[0]}")
print(f"Columnas: {df.shape[1]}")

# Columnas
print("\n2. NOMBRES DE LAS VARIABLES")
print(df.columns.tolist())

# Tipos de datos
print("\n3. TIPOS DE DATOS")
print(df.dtypes)

# Valores nulos
print("\n4. VALORES NULOS")
print(df.isnull().sum().sort_values(ascending=False))

# Duplicados
print("\n5. REGISTROS DUPLICADOS")
print(df.duplicated().sum())

# Variable objetivo
print("\n6. DISTRIBUCIÓN DE CANCELACIONES")
print(df["is_canceled"].value_counts())
print("\nPorcentajes:")
print((df["is_canceled"].value_counts(normalize=True) * 100).round(2))

# Primeras filas
print("\n7. PRIMERAS FILAS")
print(df.head())

print("\n========== FIN DEL ANÁLISIS ==========")
