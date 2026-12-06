
# MODELO HXH
## Sistema inteligente de predicción de cancelaciones hoteleras

### 1. Descripción del proyecto

Modelo HXH es una aplicación diseñada para ayudar a las cadenas hoteleras a anticipar posibles cancelaciones de reservas mediante técnicas de Machine Learning.

El sistema permite analizar reservas, calcular probabilidades de cancelación, generar alertas y recomendar acciones comerciales.

### 2. Objetivos

- Predecir posibles cancelaciones hoteleras.
- Identificar reservas con riesgo elevado.
- Generar alertas automáticas.
- Recomendar promociones inteligentes.
- Gestionar reservas mediante operaciones CRUD.
- Almacenar información en una base de datos SQLite.

### 3. Tecnologías utilizadas

- Python
- Pandas y NumPy
- Scikit-learn
- FastAPI
- Streamlit
- SQLite y SQLAlchemy
- REST Countries (sustituida por World Bank API)
- Pytest

### 4. Modelos de Machine Learning

Se han desarrollado y comparado dos modelos:

- Regresión logística.
- Random Forest.

Random Forest ha sido seleccionado por obtener mejores resultados en las métricas de evaluación.

Resultados principales:

- Accuracy: 77,74 %
- Precision: 56,29 %
- Recall: 85,06 %
- F1-score: 67,75 %
- ROC-AUC: 88,64 %

### 5. Funcionalidades

- Predicción de cancelaciones.
- Gestión de reservas (CRUD).
- Alertas de cancelación.
- Promociones inteligentes.
- Consulta de información de países mediante una API externa.
- Dashboard interactivo.

### 6. Estructura del proyecto

- api/: API desarrollada con FastAPI.
- database/: conexión y modelos de SQLite.
- desktop/: interfaz gráfica con Streamlit.
- ml/: análisis, preparación y entrenamiento.
- data/: conjuntos de datos.
- models/: modelos entrenados.
- docs/: documentación y gráficos.
- tests/: pruebas automáticas.

### 7. Ejecución

Iniciar la API:

uv run uvicorn api.main:app --reload

Iniciar la interfaz:

uv run streamlit run desktop/app.py

Ejecutar pruebas:

uv run pytest -v

### 8. Fuente de datos

Hotel Booking Demand Dataset.

Fuente: Kaggle.

https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand

El conjunto contiene información histórica de reservas hoteleras de dos hoteles situados en Portugal.

### 9. Evaluación

El sistema ha sido evaluado mediante una división de entrenamiento y prueba del 80/20.

Las métricas utilizadas han sido Accuracy, Precision, Recall, F1-score y ROC-AUC.
