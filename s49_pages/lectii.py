# Pagina Lectii  (README: Pasul 7)
#
# Lista cu lectiile, filtrata dupa categorie, cu buton de stergere.
#
# De facut:
#   TODO 7.1   filtrul de categorie
#   TODO 7.2   butonul Sterge

import streamlit as st
from comun import api

st.title("📚 Lectii de educatie financiara")

CATEGORII = ["Toate", "Buget", "Economii", "Credite", "Investitii", "Pensie", "Altele"]

categorie = st.sidebar.selectbox("Categorie", CATEGORII)

# TODO 7.1 - filtrul
#   "Toate" nu e o categorie adevarata. Cand e ales, nu trimiti parametrul
#   deloc, altfel API-ul raspunde cu 422. Pentru orice alta optiune, params
#   primeste cheia "categorie".
params = {}
if categorie != "Toate":
    params["categorie"] = categorie

ok, lectii = api("GET", "/lectii", params=params)
if not ok:
    st.error(lectii)
    st.stop()

if not lectii:
    st.info("Nicio lectie pentru categoria aleasa. Adauga una din 'Adauga lectie'.")
    st.stop()

st.caption(f"{len(lectii)} lectii")

for l in lectii:
    with st.container(border=True):
        c_info, c_sterge = st.columns([6, 1])

        with c_info:
            st.markdown(f"**{l['titlu']}**")
            st.caption(f"{l['categorie']} · adaugata pe {l['data']} · {len(l['continut'])} caractere")
            with st.expander("Citeste lectia"):
                st.markdown(l["continut"])

        with c_sterge:
            if st.button("Sterge", key=f"sterge_{l['id']}"):
                # TODO 7.2 - stergerea
                #   Trimiti DELETE /lectii/{id}.
                #   Daca a mers, st.rerun() reincarca pagina si lectia dispare din
                #   lista. Daca nu, afisezi eroarea cu st.error.
                ok, rez = api("DELETE", f"/lectii/{l['id']}")
                if ok:
                    st.rerun()
                else:
                    st.error(rez)
