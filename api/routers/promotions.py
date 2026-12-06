
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Reservation

router = APIRouter(prefix="/promotions", tags=["Promociones"])


@router.get("/")
def get_promotions(db: Session = Depends(get_db)):

    reservas = (
        db.query(Reservation)
        .filter(Reservation.cancellation_probability.isnot(None))
        .order_by(Reservation.cancellation_probability.desc())
        .all()
    )

    recomendaciones = []

    for reserva in reservas:

        riesgo = reserva.risk_level

        if riesgo == "Bajo":
            accion = "No requiere ninguna acción especial"

        elif riesgo == "Medio":
            accion = "Recomendar recordatorio de confirmación"

        elif riesgo == "Alto":
            accion = "Recomendar contacto personalizado"

        else:
            accion = "Recomendar oferta o flexibilidad en la reserva"

        recomendaciones.append({
            "id_reserva": reserva.id,
            "cliente": reserva.customer_name,
            "probabilidad_cancelacion": reserva.cancellation_probability,
            "nivel_riesgo": riesgo,
            "recomendacion": accion,
            "estado": "Pendiente de aprobación"
        })

    return {
        "total_recomendaciones": len(recomendaciones),
        "recomendaciones": recomendaciones
    }
