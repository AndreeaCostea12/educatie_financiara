# s49_app.py - API-ul  (README: Pasul 5)
#
# Rutele prin care paginile Streamlit ajung la MySQL, la Chroma si la profesorul.
#
# De facut:
#   TODO 5.1a   GET /lectii
#   TODO 5.1b   POST /lectii
#   TODO 5.1c   DELETE /lectii/{lectie_id}
#   TODO 5.2    GET /cauta
#   TODO 5.3    POST /chat
#
# Regula de baza: ce adaugi sau stergi in MySQL, adaugi sau stergi si in Chroma.
#
# Pornire: python3 s49_app.py, apoi deschizi http://127.0.0.1:8005/docs

from fastapi import Depends, FastAPI, HTTPException

import s49_model
import s49_rag
from s49_model import get_db, init_db
from s49_schema import Categorie, LectieNoua, CerereChat, RaspunsChat
from s49_agent import ruleaza_agent


# La pornire: tabela + lectiile initiale in MySQL, apoi toate lectiile
# din MySQL copiate in indexul Chroma.
init_db()
with s49_model.SessionLocal() as s:
    s49_rag.indexeaza_toate(s49_model.toate_lectiile(s))

app = FastAPI(title="Educatie financiara personala", version="1.0.0 (s49, RAG)")


# Obiectul Lectie din SQLAlchemy nu poate fi trimis direct ca JSON -
# il transformam intr-un dictionar (data devine text: "2026-12-06").
def lectie_dict(l):
    return {"id": l.id, "titlu": l.titlu, "categorie": l.categorie,
            "continut": l.continut, "data": l.data.isoformat()}


# #############################################################
# PARTEA 1 - LECTII  (README: Pasul 5)
# #############################################################
# Regula proiectului: ce schimbi in MySQL, schimbi si in Chroma.


# TODO 5.1a - GET /lectii?categorie=Credite
#   Intoarce lectiile ca lista de dictionare (cu lectie_dict).
#   categorie e optionala. Cand vine, e un membru din enum, iar functia din
#   s49_model vrea textul, adica categorie.value.
@app.get("/lectii")
def lista_lectii(categorie: Categorie | None = None, db=Depends(get_db)):
    ...


# TODO 5.1b - POST /lectii
#   Daca titlul exista deja: 400, cu un mesaj pe care il intelege oricine,
#   de exemplu "lectia 'Fondul de urgenta' exista deja".
#   Altfel: salvezi in MySQL, pui lectia si in Chroma, apoi o intorci.
#
#   Daca uiti de Chroma, lectia apare in lista, dar profesorul nu o gaseste
#   pana repornesti serverul. Greseala asta nu se vede usor, asa ca
#   verific-o: adaugi, apoi cauti imediat cu /cauta.
@app.post("/lectii", status_code=201)
def adauga_lectie(data: LectieNoua, db=Depends(get_db)):
    ...


# TODO 5.1c - DELETE /lectii/{lectie_id}
#   Daca nu exista: 404.
#   Altfel: o stergi din MySQL si din Chroma, apoi intorci {"sters": lectie_id}.
@app.delete("/lectii/{lectie_id}")
def sterge_lectie(lectie_id: int, db=Depends(get_db)):
    ...


# #############################################################
# PARTEA 2 - CAUTARE  (README: Pasul 5)
# #############################################################


# TODO 5.2 - GET /cauta?intrebare=...&n=2
#   Doar cautarea in Chroma, fara modelul de chat.
#   n trebuie sa fie intre 1 si 5. Altfel raspunzi cu 400.
@app.get("/cauta")
def cauta(intrebare: str, n: int = 2):
    ...


# #############################################################
# PARTEA 3 - CHAT  (README: Pasul 5, dupa ce merge agentul)
# #############################################################


# TODO 5.3 - POST /chat
#   1. ruleaza_agent vrea istoricul ca lista de dictionare, dar data.istoric
#      e o lista de MesajChat. Faci .model_dump() pe fiecare.
#   2. Apelul la OpenAI poate pica (cheie gresita, fara internet, limita
#      depasita). Prinzi exceptia si raspunzi cu 502 si mesajul
#      "Eroare la modelul AI: ...".
#      502 inseamna "serverul meu merge, dar cel de care depinde a dat eroare".
#   3. Intorci un RaspunsChat.
@app.post("/chat", response_model=RaspunsChat)
def chat(data: CerereChat):
    ...


import uvicorn
uvicorn.run(app, host="127.0.0.1", port=8005)
