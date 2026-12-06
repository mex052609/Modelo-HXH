
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ml.predicciones import predecir_cancelacion
from api.routers.reservations import router as reservations_router
from api.routers.alerts import router as alerts_router
from api.routers.promotions import router as promotions_router

app = FastAPI(
    title="Modelo HXH",
    description="API para predecir cancelaciones hoteleras",
    version="1.0.0"
)
app.include_router(reservations_router)
app.include_router(alerts_router)
app.include_router(promotions_router)


class PredictionRequest(BaseModel):
    reserva: dict[str, Any]


@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a la API de Modelo HXH",
        "estado": "Funcionando"
    }


@app.get("/health")
def comprobar_estado():
    return {"estado": "OK"}


@app.post("/predict")
def predecir(request: PredictionRequest):

    try:
        resultado = predecir_cancelacion(request.reserva)
        return resultado

    except (KeyError, ValueError, TypeError) as error:
        raise HTTPException(
            status_code=422,
            detail=f"Datos de reserva incorrectos: {error}"
        )
