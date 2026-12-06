
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_inicio():
    respuesta = client.get("/")
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "Funcionando"


def test_health():
    respuesta = client.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "OK"


def test_obtener_reservas():
    respuesta = client.get("/reservations/")
    assert respuesta.status_code == 200
    assert isinstance(respuesta.json(), list)


def test_obtener_alertas():
    respuesta = client.get("/alerts/")
    assert respuesta.status_code == 200
    assert "total_alertas" in respuesta.json()


def test_obtener_promociones():
    respuesta = client.get("/promotions/")
    assert respuesta.status_code == 200
    assert "total_recomendaciones" in respuesta.json()
