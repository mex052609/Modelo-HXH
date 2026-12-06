
from database.connection import engine, Base
from database import models

def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("Base de datos creada correctamente.")
    print("Tabla reservations creada correctamente.")

if __name__ == "__main__":
    initialize_database()
