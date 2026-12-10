# s49_schema.py - validarea datelor  (README: Pasul 2)
#
# Aici descrii cum trebuie sa arate datele care vin din formulare. Daca un
# camp nu respecta regula, FastAPI raspunde singur cu 422 si spune care
# camp e gresit. Nu scrii niciun if pentru asta.
#
# De facut:
#   TODO 2.1a   Categorie
#   TODO 2.1b   LectieNoua
#   TODO 2.2a   MesajChat
#   TODO 2.2b   CerereChat
#   TODO 2.2c   ApelTool
#   TODO 2.2d   RaspunsChat

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


# #############################################################
# PARTEA 1 - LECTIA  (README: Pasul 2)
# #############################################################


# TODO 2.1a - Categorie(str, Enum)
#   Singurele categorii acceptate:
#     "Buget", "Economii", "Credite", "Investitii", "Pensie", "Altele"
#
#   Un membru arata asa:
#     BUGET = "Buget"
class Categorie(str, Enum):
    BUGET = "Buget"
    ECONOMII = "Economii"
    CREDITE = "Credite"
    INVESTITII = "Investitii"
    PENSIE = "Pensie"
    ALTELE = "Altele"


# TODO 2.1b - LectieNoua(BaseModel)
#   Ce trimite formularul "Adauga lectie". Fara id si fara data, pe acelea
#   le completeaza baza de date.
#
#     titlu      str         intre 3 si 200 de caractere
#     categorie  Categorie
#     continut   str         minim 50 de caractere (dintr-o lectie de o propozitie
#                                profesorul nu are ce explica)
#
#   Verifica:
#     LectieNoua(titlu="Asigurarea locuintei", categorie="Asigurari", continut="...")
#     trebuie sa dea ValidationError, pentru ca "Asigurari" nu e in lista.
class LectieNoua(BaseModel):
    titlu: str = Field(min_length=3, max_length=200)
    categorie: Categorie
    continut: str = Field(min_length=50)


# #############################################################
# PARTEA 2 - CHATUL CU PROFESORUL  (README: Pasul 2)
# #############################################################
# Serverul nu tine minte conversatia. La fiecare mesaj, Streamlit trimite
# tot istoricul, iar serverul raspunde cu textul + lectiile folosite.
#
#   cerere:   {"mesaj": "Ce este DAE?",
#              "istoric": [{"role": "user", "content": "Salut"}, ...]}
#
#   raspuns:  {"raspuns": "DAE este costul total al unui credit...",
#              "apeluri": [{"tool": "cauta_in_lectii",
#                           "rezultat": "[Creditele: DAE, ...]\n..."}]}


# TODO 2.2a - MesajChat: un mesaj din istoric
#   role     doar "user" sau "assistant" (foloseste Literal[...])
#   content  str
class MesajChat(BaseModel):
    role: Literal["user", "assistant"]
    content: str


# TODO 2.2b - CerereChat: ce trimite pagina Profesor AI
#   mesaj    str, nu are voie sa fie gol
#   istoric  lista de MesajChat, goala daca nu vine nimic
class CerereChat(BaseModel):
    mesaj: str = Field(min_length=1)
    istoric: list[MesajChat] = []


# TODO 2.2c - ApelTool: o cautare facuta de profesor
#   tool      str, numele tool-ului (de exemplu "cauta_in_lectii")
#   rezultat  str, textul gasit. Il aratam sub raspuns, la "Surse".
class ApelTool(BaseModel):
    tool:str
    rezultat:str


# TODO 2.2d - RaspunsChat: ce trimite serverul inapoi
#   raspuns  str
#   apeluri  lista de ApelTool
class RaspunsChat(BaseModel):
    raspuns: str
    apeluri: list[ApelTool]
