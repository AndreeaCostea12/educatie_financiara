# comun.py - legatura dintre pagini si API  (README: Pasul 6, gata scris)
#
# Aici nu ai nimic de scris, dar uita-te cum se foloseste api(...):
#
#   ok, rezultat = api("GET", "/lectii", params={"categorie": "Credite"})
#
#   ok = True   rezultat e JSON-ul trimis de server
#   ok = False  rezultat e un mesaj de eroare, gata de pus in st.error(...)
#
# Portul din API_URL trebuie sa fie acelasi cu cel din s49_app.py.

import requests

API_URL = "http://127.0.0.1:8005"


# timeout: agentul de la /chat poate dura mai mult de 5 secunde,
# asa ca pagina Profesor AI trimite timeout=60
def api(metoda: str, cale: str, timeout: int = 5, **kwargs):
    try:
        r = requests.request(metoda, f"{API_URL}{cale}", timeout=timeout, **kwargs)
    except requests.exceptions.ConnectionError:
        return False, "Nu pot contacta API-ul. Ai pornit `python3 s49_app.py` intr-un alt terminal?"
    except requests.exceptions.Timeout:
        return False, "API-ul a raspuns prea greu (timeout)."

    if r.status_code >= 400:
        try:
            detaliu = r.json().get("detail", r.text)
        except ValueError:
            return False, r.text

        if isinstance(detaliu, list):
            mesaje = []
            for e in detaliu:
                camp = ".".join(str(p) for p in e["loc"] if p not in ("body", "query", "path"))
                mesaje.append(f"{camp}: {e['msg']}")
            return False, "; ".join(mesaje)
        return False, str(detaliu)

    return True, (r.json() if r.content else None)
