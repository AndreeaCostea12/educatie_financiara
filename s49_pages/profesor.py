# Pagina Profesor AI, adica RAG-ul complet  (README: Pasul 7)
#
#   R  Retrieval    tool-ul cauta_in_lectii gaseste lectiile
#   A  Augmented    lectiile gasite ajung la modelul de chat
#   G  Generation   modelul scrie raspunsul pe baza lor
#
# Serverul nu tine minte nimic intre mesaje. Pagina pastreaza conversatia
# in st.session_state si o trimite toata la fiecare POST /chat.
#
# De facut:
#   TODO 7.5   istoricul trimis la server
#   TODO 7.6   memoria conversatiei

import streamlit as st
from comun import api

st.title("🎓 Profesorul tau de finante personale")
st.caption("Exemple: *Cheltuiesc 4000 de lei pe luna - cat ar trebui sa am deoparte?* · "
           "*Ce e DAE?* · *De ce sa platesc cardul de credit inainte sa investesc?*")

with st.expander("ℹ️ Cum functioneaza pagina asta? (RAG complet)"):
    st.markdown(
        "Aceasta pagina este **sistemul RAG complet**. La fiecare intrebare:\n"
        "1. **R**etrieval - se cauta in lectii, exact ca in pagina *Cautare*\n"
        "2. **A**ugmented - lectiile gasite sunt date modelului de chat\n"
        "3. **G**eneration - modelul citeste lectiile si scrie raspunsul\n\n"
        "Lectiile folosite apar sub fiecare raspuns, la **📚 Surse**. Daca "
        "raspunsul contine ceva ce nu apare in surse, modelul a inventat.\n\n"
        "Profesorul explica notiuni - **nu** recomanda produse financiare concrete."
    )

if "messages" not in st.session_state:
    st.session_state.messages = []   # [{"role", "content", "apeluri"}]


def arata_apeluri(apeluri):
    if apeluri:
        with st.expander("📚 Surse - lectiile gasite"):
            for a in apeluri:
                st.caption(a["rezultat"])


for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        arata_apeluri(m.get("apeluri"))


mesaj = st.chat_input("Intreaba-ma despre bani...")

if mesaj:
    with st.chat_message("user"):
        st.markdown(mesaj)

    # TODO 7.5 - istoricul pentru server
    #   In st.session_state.messages, raspunsurile profesorului au si cheia
    #   "apeluri". Serverul nu o accepta (vezi MesajChat in s49_schema.py),
    #   asa ca din fiecare mesaj trimiti doar "role" si "content".
    istoric = []
    istoric = [{"role": m["role"], "content": m["content"]}
               for m in st.session_state.messages]

    with st.chat_message("assistant"):
        with st.spinner("Caut in lectii..."):
            ok, rezultat = api("POST", "/chat", json={"mesaj": mesaj, "istoric": istoric}, timeout=60)
        if not ok:
            st.error(rezultat)
            st.stop()
        st.markdown(rezultat["raspuns"])
        arata_apeluri(rezultat["apeluri"])

    # TODO 7.6 - memoria conversatiei
    #   Adaugi in st.session_state.messages doua mesaje:
    #     {"role": "user", ...}        intrebarea utilizatorului
    #     {"role": "assistant", ...}   raspunsul profesorului, cu tot cu "apeluri"
    #   Fara asta, la urmatoarea intrebare conversatia dispare de pe ecran, iar
    #   profesorul nu mai stie despre ce ati vorbit.
    st.session_state.messages.append({"role": "user", "content": mesaj})
    st.session_state.messages.append({"role": "assistant",
                                      "content": rezultat["raspuns"],
                                      "apeluri": rezultat["apeluri"]})

if st.session_state.messages and st.sidebar.button("Conversatie noua"):
    st.session_state.messages = []
    st.rerun()
