
import requests


def obtener_informacion_pais(country_code):
    codigo = country_code.strip().upper()

    url = f"https://api.worldbank.org/v2/country/{codigo}"

    try:
        response = requests.get(
            url,
            params={"format": "json"},
            timeout=15
        )
        response.raise_for_status()

        resultado = response.json()

        if len(resultado) < 2 or not resultado[1]:
            return None

        pais = resultado[1][0]

        return {
            "codigo": pais["id"],
            "pais": pais["name"],
            "region": pais["region"]["value"],
            "nivel_ingresos": pais["incomeLevel"]["value"],
            "capital": pais["capitalCity"]
        }

    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as error:
        print("ERROR AL CONSULTAR EL PAÍS:", error)
        return None
