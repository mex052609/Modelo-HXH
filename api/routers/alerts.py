
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Reservation

router = APIRouter(prefix="/alerts", tags=["Alertas"])


@router.get("/")
def get_alerts(db: Session = Depends(get_db)):

    alertas = (
        db.query(Reservation)
        .filter(Reservation.risk_level.in_(["Alto", "Muy alto"]))
        .order_by(Reservation.cancellation_probability.desc())
        .all()
    )

    return {
        "total_alertas": len(alertas),
        "alertas": [
            {
                "id": reserva.id,
                "cliente": reserva.customer_name,
                "email": reserva.email,
                "probabilidad_cancelacion": reserva.cancellation_probability,
                "nivel_riesgo": reserva.risk_level
            }
            for reserva in alertas
        ]
    }
