# s49_model.py - baza de date  (README: Pasul 1)
#
# Aici stau lectiile in MySQL. Fisierul nu stie nimic de FastAPI sau de
# Chroma: doar citeste si scrie in tabela.
#
# De facut:
#   TODO 1.2    clasa Lectie
#   TODO 1.4a   adauga_lectie
#   TODO 1.4b   toate_lectiile
#   TODO 1.4c   gaseste_lectie_dupa_titlu
#   TODO 1.4d   sterge_lectie
#
# Gata scrise: conexiunea (schimbi doar userul si parola), init_db,
# incarcarea fisierelor din lectii/ si get_db.

import os
from datetime import date

from sqlalchemy import create_engine, String, Text, select, URL
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

# #############################################################
# PARTEA 0 - CONEXIUNEA LA MySQL  (gata scrisa)
# #############################################################
# Userul si parola de MySQL se citesc din variabilele de mediu
# MYSQL_USER si MYSQL_PASSWORD (nu se scriu in cod).
#   Windows: setx MYSQL_USER "userul_tau"   si   setx MYSQL_PASSWORD "parola_ta"

user = os.getenv("MYSQL_USER", "root")
password = os.getenv("MYSQL_PASSWORD", "")
engine = create_engine(f"mysql+pymysql://{user}:{password}@localhost:3306/curs")
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
engine = create_engine(URL.create(
    "mysql+pymysql",
    username=user,
    password=password,
    host="localhost",
    port=3306,
    database="curs",
))
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


# #############################################################
# PARTEA 1 - TABELA Lectie  (README: Pasul 1)
# #############################################################
# MySQL e locul unde lectiile stau intregi, permanent.
# Chroma (s49_rag.py) tine doar o copie pentru cautarea dupa sens.


# TODO 1.2 - clasa Lectie, tabela "s49_lectie"
#   Un rand din tabela = o lectie, de exemplu "Fondul de urgenta".
#
#   Coloanele:
#     id         int    cheie primara, autoincrement
#     titlu      str    String(200), unique (titlul nu se repeta)
#     categorie  str    String(30), de exemplu "Credite"
#     continut   str    Text. Textul are mii de caractere, String(...) nu ajunge.
#     data       date   ziua in care a fost adaugata
#
#   Scrie si __str__, ca print(lectie) sa afiseze:
#     Lectie #3: Fondul de urgenta (Economii, 2210 caractere)
class Lectie(Base):
    __tablename__ = "s49_lectie"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    titlu: Mapped[str] = mapped_column(String(200), unique=True)
    categorie: Mapped[str] = mapped_column(String(30))
    continut: Mapped[str] = mapped_column(Text)
    data: Mapped[date]

    def __str__(self):
        return f"Lectie #{self.id}: {self.titlu} ({self.categorie}, {len(self.continut)} caractere)"


# #############################################################
# PARTEA 1b - PORNIREA BAZEI DE DATE  (gata scrisa)
# #############################################################


def reset_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


# La prima pornire, tabela se umple cu fisierele din folderul lectii/.
# Prima linie din fisier = titlul, restul = continutul.
FOLDER_LECTII = "lectii"

CATEGORIE_PE_FISIER = {
    "buget_personal.txt": "Buget",
    "fond_de_urgenta.txt": "Economii",
    "dobanda_compusa.txt": "Economii",
    "inflatia.txt": "Economii",
    "credite_dae.txt": "Credite",
    "card_de_credit.txt": "Credite",
    "investitii_etf.txt": "Investitii",
    "pensii_piloni.txt": "Pensie",
}


def adauga_date_initiale(s):
    if s.scalars(select(Lectie)).all():
        return

    for nume_fisier in sorted(os.listdir(FOLDER_LECTII)):
        cale = os.path.join(FOLDER_LECTII, nume_fisier)
        with open(cale, encoding="utf-8") as f:
            text = f.read()

        prima_linie, rest = text.split("\n", 1)
        categorie = CATEGORIE_PE_FISIER.get(nume_fisier, "Altele")
        s.add(Lectie(titlu=prima_linie.strip(), categorie=categorie,
                     continut=rest.strip(), data=date.today()))
    s.commit()


def init_db():
    Base.metadata.create_all(engine)
    with SessionLocal() as s:
        adauga_date_initiale(s)


# #############################################################
# PARTEA 2 - FUNCTIILE CRUD  (README: Pasul 1)
# #############################################################
# Toate primesc ca prim parametru sesiunea s. Nu stiu nimic de
# FastAPI sau Chroma - doar citesc si scriu in MySQL.


# TODO 1.4a - adauga_lectie(s, titlu, categorie, continut)
#   Creezi o lectie cu data de azi, o salvezi (s.add, apoi s.commit) si
#   o intorci. Dupa commit obiectul are si id. Iti trebuie in s49_rag.py,
#   cand pui lectia in Chroma.
def adauga_lectie(s, titlu, categorie, continut):
    lectie = Lectie(titlu=titlu, categorie=categorie,
                    continut=continut, data=date.today())
    s.add(lectie)
    s.commit()
    return lectie


# TODO 1.4b - toate_lectiile(s, categorie=None)
#   Intoarce lectiile in ordine alfabetica dupa titlu.
#   Daca primesti o categorie, pastrezi doar lectiile din ea.
#
#   Pont: pornesti de la select(Lectie), adaugi .where(...) doar daca ai
#   categorie, apoi .order_by(...).
def toate_lectiile(s, categorie=None):
    if categorie:
        return s.scalars(select(Lectie).where(Lectie.categorie == categorie).order_by(Lectie.titlu)).all()
    return s.scalars(select(Lectie).order_by(Lectie.titlu)).all()


# TODO 1.4c - gaseste_lectie_dupa_titlu(s, titlu)
#   Intoarce lectia cu titlul dat, sau None daca nu exista.
#   API-ul o cheama inainte de salvare, ca sa raspunda cu un mesaj clar la un
#   titlu duplicat, in loc sa lase MySQL sa arunce o eroare de unique.
def gaseste_lectie_dupa_titlu(s, titlu):
    return s.scalar(select(Lectie).where(Lectie.titlu == titlu))


# TODO 1.4d - sterge_lectie(s, lectie_id)
#   Daca lectia exista: o stergi, faci commit si intorci True.
#   Daca nu exista: intorci False.
#
#   Pont: s.get(Lectie, lectie_id) intoarce obiectul sau None.
def sterge_lectie(s, lectie_id):
    lectie = s.get(Lectie, lectie_id)
    if lectie is None:
        return False
    s.delete(lectie)
    s.commit()
    return True


# #############################################################
# PARTEA 3 - get_db()  (gata scrisa)
# #############################################################


def get_db():
    s = SessionLocal()
    try:
        yield s
    finally:
        s.close()
