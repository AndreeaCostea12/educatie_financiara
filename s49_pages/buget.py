# Pagina Calculator de buget  (EXTRA, fara AI)
#
# Regula 50/30/20 din lectia "Bugetul personal si regula 50/30/20":
#   50% nevoi, 30% dorinte, 20% economii si datorii.
# Doar Python si Streamlit: nu apeleaza API-ul si nici OpenAI.

import streamlit as st

st.title("🧮 Calculator de buget 50/30/20")
st.caption("Scrie venitul net lunar si vezi cum il imparti dupa regula 50/30/20.")

venit = st.number_input("Venit net lunar (lei)", min_value=0, value=6000, step=100)

nevoi = venit * 0.50
dorinte = venit * 0.30
economii = venit * 0.20

c1, c2, c3 = st.columns(3)
c1.metric("50% nevoi", f"{nevoi:,.0f} lei")
c2.metric("30% dorinte", f"{dorinte:,.0f} lei")
c3.metric("20% economii", f"{economii:,.0f} lei")

st.markdown("**Nevoi:** chirie sau rata, utilitati, mancare, transport  \n"
            "**Dorinte:** iesiri, haine, hobby-uri, vacante  \n"
            "**Economii:** fond de urgenta, investitii, rambursari in plus")

st.divider()
st.subheader("Cheltuielile tale reale pe nevoi")
nevoi_reale = st.number_input("Cat cheltuiesti pe luna pe nevoi (lei)",
                              min_value=0, value=int(nevoi), step=100)

if nevoi_reale > nevoi:
    dorinte_ramase = venit - nevoi_reale - economii
    st.warning(f"Nevoile depasesc 50% cu {nevoi_reale - nevoi:,.0f} lei. "
               f"Diferenta se ia din dorinte, nu din economii: "
               f"raman {max(dorinte_ramase, 0):,.0f} lei pentru dorinte.")
    if dorinte_ramase < 0:
        st.error("Nevoile si economiile depasesc venitul. Bugetul trebuie revazut.")
else:
    st.success("Nevoile se incadreaza in 50% din venit.")
