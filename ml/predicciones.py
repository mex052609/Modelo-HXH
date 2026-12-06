
from pathlib import Path

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "random_forest.joblib"

model = joblib.load(MODEL_PATH)


def clasificar_riesgo(probabilidad):

    if probabilidad < 0.30:
        return "Bajo"

    elif probabilidad < 0.60:
        return "Medio"

    elif probabilidad < 0.80:
        return "Alto"

    else:
        return "Muy alto"


def predecir_cancelacion(datos_reserva):

    reserva = pd.DataFrame([datos_reserva])

    probabilidad = model.predict_proba(reserva)[0][1]

    riesgo = clasificar_riesgo(probabilidad)

    return {
        "probabilidad_cancelacion": round(float(probabilidad), 4),
        "riesgo": riesgo,
        "prediccion": int(probabilidad >= 0.5)
    }
