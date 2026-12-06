
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON

from database.connection import Base


class Reservation(Base):

    __tablename__ = "reservations"

    # Identificador único
    id = Column(Integer, primary_key=True, index=True)

    # Información básica
    customer_name = Column(String, nullable=False)
    email = Column(String, nullable=True)

    # Datos utilizados por el modelo predictivo
    reservation_data = Column(JSON, nullable=False)

    # Resultado de la predicción
    cancellation_probability = Column(Float, nullable=True)
    risk_level = Column(String, nullable=True)
    predicted_cancellation = Column(Boolean, nullable=True)

    # Estado real de la reserva (si se conoce)
    actual_cancellation = Column(Boolean, nullable=True)

    # Fecha de registro
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
