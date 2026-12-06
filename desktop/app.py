
import streamlit as st
import requests

# Configuración de la aplicación
st.set_page_config(
    page_title="Modelo HXH",
    page_icon="🏨",
    layout="wide"
)


API_URL = "http://127.0.0.1:8000"

# Menú lateral
st.sidebar.title("🏨 MODELO HXH")
st.sidebar.caption("Sistema inteligente de gestión hotelera")

pagina = st.sidebar.radio(
    "Navegación",
    [
        "Dashboard",
        "Reservas",
        "Predicciones",
        "Alertas",
        "Promociones"
    ]
)

# Página principal

if pagina == "Dashboard":
    st.title("Dashboard")
    st.subheader("Resumen general del hotel")

    try:
        respuesta = requests.get(f"{API_URL}/reservations/", timeout=10)
        respuesta.raise_for_status()
        reservas = respuesta.json()

        respuesta_alertas = requests.get(
            f"{API_URL}/alerts/",
            timeout=10
        )
        respuesta_alertas.raise_for_status()
        alertas = respuesta_alertas.json()

        total_reservas = len(reservas)
        total_alertas = alertas["total_alertas"]

        cancelaciones_previstas = sum(
            1 for r in reservas
            if r["predicted_cancellation"] is True
        )

        riesgo_medio = (
            sum(
                r["cancellation_probability"] or 0
                for r in reservas
            ) / total_reservas
            if total_reservas > 0 else 0
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total reservas", total_reservas)
        col2.metric("Alertas activas", total_alertas)
        col3.metric("Cancelaciones previstas", cancelaciones_previstas)
        col4.metric("Riesgo medio", f"{riesgo_medio:.1%}")

        st.divider()
        st.subheader("Últimas reservas")

        if reservas:
            st.dataframe(
                [
                    {
                        "ID": r["id"],
                        "Cliente": r["customer_name"],
                        "Riesgo": r["risk_level"],
                        "Probabilidad": f'{r["cancellation_probability"]:.1%}'
                        if r["cancellation_probability"] is not None
                        else "Sin datos"
                    }
                    for r in reservas
                ],
                use_container_width=True
            )
            
            st.divider()
            st.subheader("Modificar o eliminar una reserva")

            reserva_seleccionada = st.selectbox(
                "Selecciona una reserva",
                reservas,
                format_func=lambda r: f'ID {r["id"]} - {r["customer_name"]}'
            )

            with st.form("modificar_reserva"):
                nuevo_nombre = st.text_input(
                    "Nombre del cliente",
                    value=reserva_seleccionada["customer_name"]
                )

                nuevo_email = st.text_input(
                    "Correo electrónico",
                    value=reserva_seleccionada["email"] or ""
                )

                guardar = st.form_submit_button("Guardar cambios")

                if guardar:
                    try:
                        respuesta = requests.put(
                            f'{API_URL}/reservations/{reserva_seleccionada["id"]}',
                            json={
                                "customer_name": nuevo_nombre,
                                "email": nuevo_email,
                                "reservation_data": reserva_seleccionada["reservation_data"]
                            },
                            timeout=30
                        )
                        respuesta.raise_for_status()
                        st.success("Reserva modificada correctamente.")
                        st.rerun()

                    except requests.RequestException as error:
                        st.error(f"Error al modificar: {error}")

            confirmar_eliminar = st.checkbox(
                "Confirmo que quiero eliminar esta reserva"
            )

            if st.button("Eliminar reserva", type="secondary"):
                if confirmar_eliminar:
                    try:
                        respuesta = requests.delete(
                            f'{API_URL}/reservations/{reserva_seleccionada["id"]}',
                            timeout=10
                        )
                        respuesta.raise_for_status()
                        st.success("Reserva eliminada correctamente.")
                        st.rerun()

                    except requests.RequestException as error:
                        st.error(f"Error al eliminar: {error}")
                else:
                    st.warning("Confirma primero que quieres eliminar la reserva.")

        else:
            st.info("Todavía no hay reservas registradas.")

    except requests.RequestException:
        st.error("No se puede conectar con la API. Comprueba que FastAPI esté funcionando.")



elif pagina == "Reservas":
    st.title("Gestión de reservas")

    # Formulario para crear reservas
    with st.expander("➕ Crear nueva reserva"):
        with st.form("formulario_reserva"):

            st.subheader("Datos del cliente")
            nombre = st.text_input("Nombre del cliente")
            email = st.text_input("Correo electrónico")

            st.subheader("Datos de la reserva")

            hotel = st.selectbox("Hotel", ["City Hotel", "Resort Hotel"])
            lead_time = st.number_input("Antelación (días)", min_value=0, value=30)
            year = st.number_input("Año de llegada", min_value=2015, max_value=2030, value=2026)

            month = st.selectbox(
                "Mes de llegada",
                ["January", "February", "March", "April", "May", "June",
                 "July", "August", "September", "October", "November", "December"]
            )

            week = st.number_input("Semana de llegada", min_value=1, max_value=53, value=27)
            day = st.number_input("Día de llegada", min_value=1, max_value=31, value=10)

            weekend = st.number_input("Noches de fin de semana", min_value=0, value=1)
            weeknights = st.number_input("Noches entre semana", min_value=0, value=3)

            adults = st.number_input("Adultos", min_value=0, value=2)
            children = st.number_input("Niños", min_value=0, value=0)
            babies = st.number_input("Bebés", min_value=0, value=0)

            country = st.text_input("País (código ISO-3)", value="ESP")
            meal = st.selectbox("Régimen", ["BB", "HB", "FB", "SC", "Undefined"])

            market = st.selectbox(
                "Segmento de mercado",
                ["Online TA", "Offline TA/TO", "Direct", "Groups",
                 "Corporate", "Complementary", "Aviation", "Undefined"]
            )

            channel = st.selectbox(
                "Canal de distribución",
                ["TA/TO", "Direct", "Corporate", "GDS", "Undefined"]
            )

            repeated = st.selectbox("¿Cliente repetidor?", [0, 1])
            previous_cancel = st.number_input("Cancelaciones anteriores", min_value=0, value=0)
            previous_bookings = st.number_input("Reservas anteriores no canceladas", min_value=0, value=0)

            room = st.selectbox("Tipo de habitación", ["A", "B", "C", "D", "E", "F", "G", "H", "L", "P"])
            deposit = st.selectbox("Tipo de depósito", ["No Deposit", "Non Refund", "Refundable"])
            waiting = st.number_input("Días en lista de espera", min_value=0, value=0)

            customer_type = st.selectbox(
                "Tipo de cliente",
                ["Transient", "Transient-Party", "Contract", "Group"]
            )

            adr = st.number_input("Precio diario medio", min_value=0.0, value=100.0)
            parking = st.number_input("Plazas de aparcamiento", min_value=0, value=0)
            special = st.number_input("Solicitudes especiales", min_value=0, value=1)

            enviar = st.form_submit_button("Crear reserva y predecir")

        if enviar:
            if not nombre.strip():
                st.error("Introduce el nombre del cliente.")
            else:
                reserva_data = {
                    "hotel": hotel,
                    "lead_time": lead_time,
                    "arrival_date_year": year,
                    "arrival_date_month": month,
                    "arrival_date_week_number": week,
                    "arrival_date_day_of_month": day,
                    "stays_in_weekend_nights": weekend,
                    "stays_in_week_nights": weeknights,
                    "adults": adults,
                    "children": children,
                    "babies": babies,
                    "country": country.upper(),
                    "meal": meal,
                    "market_segment": market,
                    "distribution_channel": channel,
                    "is_repeated_guest": repeated,
                    "previous_cancellations": previous_cancel,
                    "previous_bookings_not_canceled": previous_bookings,
                    "reserved_room_type": room,
                    "deposit_type": deposit,
                    "days_in_waiting_list": waiting,
                    "customer_type": customer_type,
                    "adr": adr,
                    "required_car_parking_spaces": parking,
                    "total_of_special_requests": special
                }

                try:
                    respuesta = requests.post(
                        f"{API_URL}/reservations/",
                        json={
                            "customer_name": nombre,
                            "email": email,
                            "reservation_data": reserva_data
                        },
                        timeout=30
                    )
                    respuesta.raise_for_status()
                    resultado = respuesta.json()

                    st.success("¡Reserva creada correctamente!")
                    st.write("ID:", resultado["id"])
                    st.write(
                        "Probabilidad de cancelación:",
                        f'{resultado["cancellation_probability"]:.1%}'
                    )
                    st.write("Nivel de riesgo:", resultado["risk_level"])

                except requests.RequestException as error:
                    st.error(f"No se pudo crear la reserva: {error}")

    
    # IMPORTAR RESERVAS DESDE CSV O EXCEL
    st.divider()
    st.subheader("Importar reservas desde archivo")

    st.write(
        "Sube un archivo CSV o Excel para realizar "
        "predicciones de cancelación de varias reservas."
    )

    archivo = st.file_uploader(
        "Selecciona un archivo",
        type=["csv", "xlsx", "xls"],
        key="archivo_reservas"
    )

    if archivo is not None:
        if st.button("Importar reservas y realizar predicciones"):
            try:
                respuesta = requests.post(
                    f"{API_URL}/reservations/bulk",
                    files={
                        "file": (
                            archivo.name,
                            archivo.getvalue(),
                            archivo.type
                        )
                    },
                    timeout=120
                )

                respuesta.raise_for_status()
                resultado = respuesta.json()

                st.success(
                    f"Se han importado "
                    f"{resultado['total_reservas']} reservas correctamente."
                )

                st.subheader("Resultados de las predicciones")

                st.dataframe(
                    [
                        {
                            "Fila": r["fila"],
                            "Cliente": r["cliente"],
                            "Probabilidad": (
                                f'{r["probabilidad_cancelacion"]:.1%}'
                            ),
                            "Riesgo": r["riesgo"],
                            "Cancelación prevista": (
                                "Sí" if r["prediccion"] else "No"
                            )
                        }
                        for r in resultado["reservas"]
                    ],
                    use_container_width=True
                )

                st.info(
                    "Las reservas importadas ya están guardadas "
                    "en la base de datos."
                )

            except requests.RequestException as error:
                detalle = ""
                if error.response is not None:
                    detalle = error.response.text

                st.error(
                    f"No se ha podido importar el archivo: "
                    f"{detalle or str(error)}"
                )

   
    # Listado de reservas
    st.divider()
    st.subheader("Listado de reservas")

    try:
        respuesta = requests.get(f"{API_URL}/reservations/", timeout=10)
        respuesta.raise_for_status()
        reservas = respuesta.json()

        if reservas:
            st.dataframe(
                [
                    {
                        "ID": r["id"],
                        "Cliente": r["customer_name"],
                        "Email": r["email"],
                        "Riesgo": r["risk_level"],
                        "Probabilidad": (
                            f'{r["cancellation_probability"]:.1%}'
                            if r["cancellation_probability"] is not None
                            else "Sin datos"
                        )
                    }
                    for r in reservas
                ],
                use_container_width=True
            )
        else:
            st.info("No hay reservas registradas.")

    except requests.RequestException as error:
        st.error(f"Error al consultar las reservas: {error}")




elif pagina == "Predicciones":
    st.title("Predicción de cancelaciones")
    st.subheader("Análisis del riesgo de las reservas")

    try:
        respuesta = requests.get(
            f"{API_URL}/reservations/",
            timeout=10
        )
        respuesta.raise_for_status()
        reservas = respuesta.json()

        if reservas:
            for reserva in reservas:
                probabilidad = reserva["cancellation_probability"] or 0

                with st.expander(
                    f'Reserva {reserva["id"]} - {reserva["customer_name"]}'
                ):
                    st.metric(
                        "Probabilidad de cancelación",
                        f"{probabilidad:.1%}"
                    )

                    st.write("Nivel de riesgo:", reserva["risk_level"])

                    if reserva["predicted_cancellation"]:
                        st.warning("El modelo prevé una posible cancelación.")
                    else:
                        st.success("El modelo no prevé una cancelación.")

        else:
            st.info("No hay reservas para analizar.")

    except requests.RequestException as error:
        st.error(f"Error al consultar las predicciones: {error}")



elif pagina == "Alertas":
    st.title("Alertas de cancelación")
    st.subheader("Reservas que necesitan atención")

    try:
        respuesta = requests.get(
            f"{API_URL}/alerts/",
            timeout=10
        )
        respuesta.raise_for_status()
        datos = respuesta.json()

        st.metric("Total de alertas activas", datos["total_alertas"])

        if datos["alertas"]:
            for alerta in datos["alertas"]:
                with st.expander(
                    f'⚠️ Reserva {alerta["id"]} - {alerta["cliente"]}'
                ):
                    st.write("Email:", alerta["email"])
                    st.write(
                        "Probabilidad de cancelación:",
                        f'{alerta["probabilidad_cancelacion"]:.1%}'
                    )
                    st.error(
                        f'Nivel de riesgo: {alerta["nivel_riesgo"]}'
                    )
        else:
            st.success("No hay reservas con riesgo alto.")

    except requests.RequestException as error:
        st.error(f"Error al consultar las alertas: {error}")



elif pagina == "Promociones":
    st.title("Promociones inteligentes")
    st.subheader("Recomendaciones para evitar cancelaciones")

    try:
        respuesta = requests.get(
            f"{API_URL}/promotions/",
            timeout=10
        )
        respuesta.raise_for_status()
        datos = respuesta.json()

        st.metric(
            "Total de recomendaciones",
            datos["total_recomendaciones"]
        )

        if datos["recomendaciones"]:
            for promocion in datos["recomendaciones"]:
                with st.expander(
                    f'Reserva {promocion["id_reserva"]} - {promocion["cliente"]}'
                ):
                    st.write(
                        "Probabilidad de cancelación:",
                        f'{promocion["probabilidad_cancelacion"]:.1%}'
                    )

                    st.write("Nivel de riesgo:", promocion["nivel_riesgo"])

                    st.info(promocion["recomendacion"])

                    st.warning("Pendiente de aprobación del hotel")

        else:
            st.success("No hay recomendaciones pendientes.")

    except requests.RequestException as error:
        st.error(f"Error al consultar las promociones: {error}")
