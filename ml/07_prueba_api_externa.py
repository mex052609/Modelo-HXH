from pathlib import Path
import sys

# Añadir la carpeta principal del proyecto a las rutas de Python
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from api.services.country_service import obtener_informacion_pais

# Probar con España
resultado = obtener_informacion_pais("ESP")

print("\n========== API REST COUNTRIES ==========")

if resultado:
    print("País:", resultado["pais"])
    print("Región:", resultado["region"])
    print("Subregión:", resultado["subregion"])
    print("\nConexión correcta.")
else:
    print("No se ha podido obtener la información.")

print("========================================")