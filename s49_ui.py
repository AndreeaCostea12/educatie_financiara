# s49_ui.py - meniul aplicatiei  (README: Pasul 6, gata scris)
#
# Aici nu ai nimic de scris. Fisierul doar leaga cele patru pagini din
# s49_pages/ intr-un meniu.
#
# Pornire, cu API-ul deja pornit in alt terminal:
#   streamlit run s49_ui.py

import streamlit as st

st.set_page_config(page_title="Educatie financiara", page_icon="💰", layout="wide")

pagina_lectii = st.Page("s49_pages/lectii.py", title="Lectii", icon="📚", default=True)
pagina_adauga = st.Page("s49_pages/adauga.py", title="Adauga lectie", icon="➕")
pagina_cautare = st.Page("s49_pages/cautare.py", title="Cautare", icon="🔎")
pagina_profesor = st.Page("s49_pages/profesor.py", title="Profesor AI", icon="🎓")
pagina_buget = st.Page("s49_pages/buget.py", title="Calculator buget", icon="🧮")   # EXTRA

navigare = st.navigation([pagina_lectii, pagina_adauga, pagina_cautare,
                          pagina_profesor, pagina_buget])

navigare.run()
