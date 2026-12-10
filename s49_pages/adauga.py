# Pagina Adauga lectie  (README: Pasul 7)
#
# Un formular care trimite o lectie noua la API. La salvare, lectia intra
# si in Chroma, deci profesorul o poate folosi imediat.
#
# De facut:
#   TODO 7.3   trimiterea formularului

import streamlit as st
from comun import api

st.title("➕ Adauga lectie")
st.caption("La salvare, lectia intra si in indexul RAG - profesorul o poate folosi imediat.")

with st.form("form_lectie_noua", clear_on_submit=True):
    c1, c2 = st.columns([3, 1])
    titlu = c1.text_input("Titlu", placeholder="ex: Asigurarea locuintei")
    categorie = c2.selectbox("Categorie", ["Buget", "Economii", "Credite",
                                           "Investitii", "Pensie", "Altele"])
    continut = st.text_area("Continut", height=300,
                            placeholder="O teava sparta la etaj poate costa cat trei salarii. "
                                        "Asigurarea locuintei...")

    trimis = st.form_submit_button("Adauga", type="primary")

if trimis:
    # TODO 7.3 - trimiterea formularului
    #   Trimiti lectia la POST /lectii. JSON-ul are cheile "titlu",
    #   "categorie" si "continut".
    #   Pune timeout=30: la salvare serverul cere si embedding-ul de la OpenAI,
    #   iar cele 5 secunde implicite nu ajung mereu.
    #
    #   Daca a mers: st.success cu titlul.
    #   Daca nu: st.error(rezultat). Incearca si cu un continut prea scurt, ca
    #   sa vezi mesajul. Vine direct din regula pusa in LectieNoua.
    ok, rezultat = api("POST", "/lectii",
                       json={"titlu": titlu, "categorie": categorie, "continut": continut},
                       timeout=30)
    if ok:
        st.success(f"Lectia '{rezultat['titlu']}' a fost salvata.")
    else:
        st.error(rezultat)
