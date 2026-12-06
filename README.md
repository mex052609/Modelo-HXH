# MODELO HXH
## Sistema inteligente de predicción de cancelaciones hoteleras

### 1. Descripción del proyecto

Modelo HXH es un sistema inteligente de gestión hotelera diseñado para anticipar posibles cancelaciones de reservas mediante técnicas de Machine Learning.

La aplicación permite analizar reservas, calcular probabilidades de cancelación, identificar clientes de riesgo, generar alertas y recomendar acciones comerciales para ayudar a los hoteles a mejorar su gestión.

El proyecto se desarrolla bajo la metodología CRISP-DM.

### 2. Objetivos del proyecto

- Predecir posibles cancelaciones hoteleras.
- Identificar reservas con riesgo elevado.
- Generar alertas para facilitar la toma de decisiones.
- Recomendar promociones y acciones comerciales.
- Gestionar reservas mediante operaciones CRUD.
- Permitir la importación masiva de reservas mediante archivos CSV y Excel.
- Almacenar información en una base de datos SQLite.
- Integrar información externa mediante una API.

### 3. Tecnologías utilizadas

- **Python:** lenguaje principal.
- **Pandas y NumPy:** tratamiento y análisis de datos.
- **Scikit-learn:** entrenamiento y evaluación de modelos.
- **FastAPI:** desarrollo de la API REST.
- **Streamlit:** interfaz gráfica de usuario.
- **SQLite y SQLAlchemy:** almacenamiento y gestión de reservas.
- **World Bank API:** enriquecimiento de información de países.
- **Pytest:** pruebas automáticas.

### 4. Dataset utilizado

**Hotel Booking Demand Dataset**

Fuente: Kaggle  
https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand

El conjunto de datos contiene aproximadamente 119.390 registros históricos de reservas de dos hoteles situados en Portugal, correspondientes al periodo 2015-2017.

La variable objetivo utilizada es `is_canceled`, que identifica si una reserva terminó siendo cancelada.

Se han realizado tareas de análisis exploratorio, limpieza, selección de variables y preparación de los datos antes del entrenamiento.

**Nota:** el contexto empresarial del proyecto plantea una aplicación para una cadena hotelera en España, aunque los datos históricos utilizados corresponden a hoteles de Portugal.

### 5. Modelos de Machine Learning

Se han desarrollado y comparado dos modelos predictivos:

- Regresión logística.
- Random Forest.

Tras evaluar sus resultados, se seleccionó Random Forest por presentar un mejor rendimiento general.

**Resultados del modelo Random Forest:**

| Métrica | Resultado |
|---|---:|
| Accuracy | 77,74 % |
| Precision | 56,29 % |
| Recall | 85,06 % |
| F1-score | 67,75 % |
| ROC-AUC | 88,64 % |

El modelo calcula la probabilidad de cancelación de cada reserva y clasifica el riesgo en cuatro niveles:

- Bajo.
- Medio.
- Alto.
- Muy alto.

### 6. Funcionalidades principales

- **Predicción de cancelaciones:** cálculo de probabilidades mediante Random Forest.
- **Gestión de reservas:** creación, consulta, modificación y eliminación.
- **Importación masiva:** carga de archivos CSV y Excel con múltiples reservas.
- **Alertas de cancelación:** identificación de reservas con riesgo elevado.
- **Promociones inteligentes:** recomendaciones de acciones comerciales según el riesgo.
- **API externa:** consulta de información de países mediante World Bank API.
- **Dashboard:** visualización de indicadores y resumen de reservas.

### 7. Arquitectura del sistema

El proyecto está organizado en cuatro componentes principales:

- **Streamlit:** interfaz gráfica utilizada por el usuario.
- **FastAPI:** API REST encargada de recibir solicitudes y gestionar la lógica del sistema.
- **Random Forest:** modelo encargado de calcular las predicciones.
- **SQLite:** base de datos utilizada para almacenar las reservas y sus resultados.

### 8. Estructura del proyecto

```text
modelo HXH/
│
├── api/                 # API desarrollada con FastAPI
│   ├── routers/         # Rutas de reservas, alertas y promociones
│   └── services/        # Servicios externos
│
├── database/            # Conexión y modelos de SQLite
│
├── desktop/             # Interfaz gráfica con Streamlit
│
├── ml/                  # Análisis, preparación y entrenamiento
│
├── data/
│   ├── raw/             # Datos originales
│   └── processed/       # Datos preparados
│
├── models/              # Modelos entrenados
│
├── docs/                # Gráficos y documentación
│
├── tests/               # Pruebas automáticas
│
├── pyproject.toml       # Dependencias y configuración
├── uv.lock              # Versiones de dependencias
├── pytest.ini           # Configuración de pruebas
└── README.md
```

### 9. Instalación y ejecución

**Requisitos previos:**
- Python 3.12.
- uv.
- Git.

**1. Clonar el repositorio**

```bash
git clone https://github.com/mex052609/Modelo-HXH.git
cd Modelo-HXH
```

**2. Instalar las dependencias**

```bash
uv sync
```

**3. Inicializar la base de datos**

```bash
uv run python -m database.init_db
```

**4. Iniciar la API**

```bash
uv run uvicorn api.main:app --reload
```

La documentación interactiva de la API estará disponible en:

http://127.0.0.1:8000/docs

**5. Iniciar la interfaz gráfica**

En una segunda terminal:

```bash
uv run streamlit run desktop/app.py
```

La aplicación estará disponible en:

http://localhost:8501

**6. Ejecutar las pruebas**

```bash
uv run pytest -v
```

### 10. Evaluación y pruebas

El modelo se ha evaluado mediante una división de los datos en entrenamiento y