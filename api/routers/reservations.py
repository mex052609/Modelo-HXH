
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from pathlib import Path
import pandas as pd

from database.connection import get_db
from database.models import Reservation
from ml.predicciones import predecir_cancelacion
from api.services.country_service import obtener_informacion_pais

router = APIRouter(prefix="/reservations", tags=["Reservas"])


# Datos que recibiremos al crear una reserva
class ReservationCreate(BaseModel):
    customer_name: str
    email: str | None = None
    reservation_data: dict


# Datos que devolveremos
class ReservationResponse(BaseModel):
    id: int
    customer_name: str
    email: str | None
    reservation_data: dict
    cancellation_probability: float | None
    risk_level: str | None
    predicted_cancellation: bool | None
    actual_cancellation: bool | None

    model_config = ConfigDict(from_attributes=True)


# Columnas necesarias para realizar predicciones
COLUMNAS_MODELO = [
    "hotel",
    "lead_time",
    "arrival_date_year",
    "arrival_date_month",
    "arrival_date_week_number",
    "arrival_date_day_of_month",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "country",
    "meal",
    "market_segment",
    "distribution_channel",
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "reserved_room_type",
    "deposit_type",
    "days_in_waiting_list",
    "customer_type",
    "adr",
    "required_car_parking_spaces",
    "total_of_special_requests"
]


# CREAR RESERVA MANUALMENTE
@router.post("/", response_model=ReservationResponse)
def create_reservation(
    data: ReservationCreate,
    db: Session = Depends(get_db)
):
    try:
        prediction = predecir_cancelacion(data.reservation_data)
    except (KeyError, ValueError, TypeError) as error:
        raise HTTPException(status_code=422, detail=str(error))

    reservation = Reservation(
        customer_name=data.customer_name,
        email=data.email,
        reservation_data=data.reservation_data,
        cancellation_probability=prediction["probabilidad_cancelacion"],
        risk_level=prediction["riesgo"],
        predicted_cancellation=bool(prediction["prediccion"])
    )

    db.add(reservation)
    db.commit()
    db.refresh(reservation)

    return reservation


# IMPORTAR MUCHAS RESERVAS DESDE CSV O EXCEL
@router.post("/bulk")
async def import_reservations(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    extension = Path(file.filename or "").suffix.lower()

    
    try:
        if extension == ".csv":
            import io

            contenido = await file.read()

            # Eliminar líneas vacías y caracteres BOM iniciales
            contenido = contenido.lstrip(b"\xef\xbb\xbf\r\n\t ")

            try:
                df = pd.read_csv(
                    io.BytesIO(contenido),
                    sep=None,
                    engine="python"
                )
            except UnicodeDecodeError:
                df = pd.read_csv(
                    io.BytesIO(contenido),
                    sep=None,
                    engine="python",
                    encoding="latin-1"
                )

        elif extension in [".xlsx", ".xls"]:
            import io

            contenido = await file.read()
            df = pd.read_excel(io.BytesIO(contenido))

        else:
            raise HTTPException(
                status_code=400,
                detail="Formato no válido. Sube un archivo CSV o Excel."
            )

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"No se ha podido leer el archivo: {str(error)}"
        )


    if df.empty:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    df.columns = df.columns.astype(str).str.strip()

    columnas_faltantes = [
        columna for columna in COLUMNAS_MODELO
        if columna not in df.columns
    ]

    if columnas_faltantes:
        raise HTTPException(
            status_code=422,
            detail={
                "mensaje": "Faltan columnas necesarias para realizar las predicciones.",
                "columnas_faltantes": columnas_faltantes
            }
        )

    reservas_creadas = []

    try:
        for indice, fila in df.iterrows():
            datos = fila[COLUMNAS_MODELO].to_dict()

            # Convertir valores de pandas/numpy a tipos compatibles con JSON
            datos_limpios = {}
            for clave, valor in datos.items():
                if pd.isna(valor):
                    datos_limpios[clave] = None
                elif hasattr(valor, "item"):
                    datos_limpios[clave] = valor.item()
                else:
                    datos_limpios[clave] = valor

            # Comprobar que la fila contiene todos los datos necesarios
            valores_vacios = [
                clave for clave, valor in datos_limpios.items()
                if valor is None
            ]

            if valores_vacios:
                raise ValueError(
                    f"Fila {indice + 2}: faltan datos en {valores_vacios}"
                )

            nombre = fila.get("customer_name", f"Cliente {indice + 1}")
            email = fila.get("email", None)

            if pd.isna(nombre):
                nombre = f"Cliente {indice + 1}"

            if pd.isna(email):
                email = None

            prediction = predecir_cancelacion(datos_limpios)

            reservation = Reservation(
                customer_name=str(nombre),
                email=str(email) if email is not None else None,
                reservation_data=datos_limpios,
                cancellation_probability=prediction["probabilidad_cancelacion"],
                risk_level=prediction["riesgo"],
                predicted_cancellation=bool(prediction["prediccion"])
            )

            db.add(reservation)
            reservas_creadas.append({
                "fila": indice + 2,
                "cliente": str(nombre),
                "probabilidad_cancelacion": prediction["probabilidad_cancelacion"],
                "riesgo": prediction["riesgo"],
                "prediccion": bool(prediction["prediccion"])
            })

        db.commit()

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail=f"No se ha podido procesar el archivo. {str(error)}"
        )

    return {
        "mensaje": "Importación realizada correctamente.",
        "total_reservas": len(reservas_creadas),
        "reservas": reservas_creadas
    }


# CONSULTAR TODAS LAS RESERVAS
@router.get("/", response_model=list[ReservationResponse])
def get_reservations(db: Session = Depends(get_db)):
    return db.query(Reservation).order_by(Reservation.id).all()


# CONSULTAR UNA RESERVA
@router.get("/{reservation_id}", response_model=dict)
def get_reservation(
    reservation_id: int,
    db: Session = Depends(get_db)
):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id
    ).first()

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail="Reserva no encontrada"
        )

    resultado = {
        "id": reservation.id,
        "customer_name": reservation.customer_name,
        "email": reservation.email,
        "reservation_data": reservation.reservation_data,
        "cancellation_probability": reservation.cancellation_probability,
        "risk_level": reservation.risk_level,
        "predicted_cancellation": reservation.predicted_cancellation,
        "actual_cancellation": reservation.actual_cancellation
    }

    country_code = reservation.reservation_data.get("country")

    if country_code:
        resultado["country_information"] = (
            obtener_informacion_pais(country_code)
        )

    return resultado


# MODIFICAR UNA RESERVA
@router.put("/{reservation_id}", response_model=ReservationResponse)
def update_reservation(
    reservation_id: int,
    data: ReservationCreate,
    db: Session = Depends(get_db)
):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id
    ).first()

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail="Reserva no encontrada"
        )

    try:
        prediction = predecir_cancelacion(data.reservation_data)
    except (KeyError, ValueError, TypeError) as error:
        raise HTTPException(status_code=422, detail=str(error))

    reservation.customer_name = data.customer_name
    reservation.email = data.email
    reservation.reservation_data = data.reservation_data
    reservation.cancellation_probability = prediction["probabilidad_cancelacion"]
    reservation.risk_level = prediction["riesgo"]
    reservation.predicted_cancellation = bool(prediction["prediccion"])

    db.commit()
    db.refresh(reservation)

    return reservation


# ELIMINAR UNA RESERVA
@router.delete("/{reservation_id}")
def delete_reservation(
    reservation_id: int,
    db: Session = Depends(get_db)
):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id
    ).first()

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail="Reserva no encontrada"
        )

    db.delete(reservation)
    db.commit()

    return {"mensaje": "Reserva eliminada correctamente"}
