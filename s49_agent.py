# s49_agent.py - profesorul  (README: Pasul 4)
#
# Un model de chat cu un singur tool, cauta_in_lectii. Cand primeste o intrebare,
# modelul decide singur daca sa caute, citeste lectiile gasite si
# raspunde pe baza lor.
#
# De facut:
#   TODO 4.1   tool-ul cauta_in_lectii
#   TODO 4.2   ruleaza_agent
#
# Gata scrise: SYSTEM_PROMPT si agentul. Citeste prompt-ul, acolo scrie ce
# are voie si ce nu are voie sa faca profesorul.
#
# Fisierul nu depinde de FastAPI sau Streamlit, asa ca il testezi direct:
#   python3 s49_agent.py

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

import s49_model
import s49_rag


# #############################################################
# PARTEA 1 - TOOL-UL  (README: Pasul 4)
# #############################################################


# TODO 4.1 - tool-ul cauta_in_lectii(intrebare)
#   Modelul nu poate chema direct s49_rag.cauta, doar prin tool-ul asta.
#   Cauti cu s49_rag.cauta si intorci totul ca un singur text, in care
#   fiecare lectie incepe cu titlul intre paranteze drepte:
#
#     [Fondul de urgenta]
#     Masina se strica intr-o marti...
#
#     [Bugetul personal si regula 50/30/20]
#     Cei mai multi oameni nu stiu...
#
#   Din titlu stie profesorul ce sursa sa citeze.
#
#   Docstring-ul de sub def conteaza: modelul il citeste ca sa decida cand
#   foloseste tool-ul.
@tool
def cauta_in_lectii(intrebare: str) -> str:
    """Cauta in lectiile de educatie financiara lectiile relevante pentru
    intrebare. Foloseste-l pentru ORICE intrebare despre bani: buget,
    economii, fond de urgenta, dobanda, inflatie, credite, carduri,
    investitii, pensii."""
    rezultate = s49_rag.cauta(intrebare)
    return "\n\n".join(f"[{r['titlu']}]\n{r['text']}" for r in rezultate)


# EXTRA - al doilea tool: calculul il face Python, nu modelul.
# Modelele de limbaj gresesc des la calcule cu puteri (1.07 la puterea 20).
@tool
def calculeaza_dobanda_compusa(suma: float, procent: float, ani: int) -> str:
    """Calculeaza cat devine o suma cu dobanda compusa.
    suma = suma initiala in lei, procent = randamentul anual in procente
    (7 pentru 7%), ani = numarul de ani. Foloseste-l pentru ORICE calcul
    de dobanda compusa, nu calcula singur."""
    valoare = suma * (1 + procent / 100) ** ani
    castig = valoare - suma
    return (f"{suma:.2f} lei la {procent}% pe an, timp de {ani} ani: "
            f"{valoare:.2f} lei (castig {castig:.2f} lei). "
            f"Calcul teoretic: randamentul nu este garantat. "
            f"Formula din lectia [Dobanda compusa]: suma x (1 + r) la puterea n.")


# #############################################################
# PARTEA 2 - AGENTUL  (gata scris)
# #############################################################
# System prompt-ul descrie rolul profesorului. Pe langa regulile RAG
# (raspunde doar din lectii, citeaza sursa, nu inventa), are si LIMITE:
# explica notiuni, dar nu recomanda produse concrete si nu promite castiguri.
SYSTEM_PROMPT = (
    "Esti un profesor de educatie financiara pentru adulti. Pentru orice "
    "intrebare despre bani folosesti tool-ul cauta_in_lectii si raspunzi DOAR "
    "pe baza lectiilor gasite. Explici clar, cu exemple simple, si aplici "
    "ideile pe situatia utilizatorului. La final spui din ce lectii ai luat "
    "informatia (titlurile dintre parantezele drepte). Daca lectiile nu acopera "
    "subiectul, spui clar asta - nu inventa. NU recomanzi actiuni, fonduri, "
    "banci sau produse concrete si NU promiti castiguri: spui ca pentru decizii "
    "personale e nevoie de un consultant financiar autorizat. "
    "Pentru orice calcul de dobanda compusa folosesti tool-ul "
    "calculeaza_dobanda_compusa, nu calculezi singur. Raspunzi scurt, in romana."
)

llm = ChatOpenAI(model="gpt-4.1-mini")

agent = create_agent(
    llm,
    tools=[cauta_in_lectii, calculeaza_dobanda_compusa],
    system_prompt=SYSTEM_PROMPT,
)


# #############################################################
# PARTEA 3 - ruleaza_agent  (README: Pasul 4)
# #############################################################


# TODO 4.2 - ruleaza_agent(mesaj, istoric) -> (raspuns, apeluri)
#   1. Pui mesajul nou la finalul istoricului, cu "role": "user", si
#      trimiti toata lista la agent.invoke({"messages": ...}).
#   2. Primesti inapoi toata conversatia, cu tot cu pasii intermediari.
#      Raspunsul final e ultimul mesaj.
#   3. Rezultatele tool-ului sunt mesajele de tip ToolMessage (verifici cu
#      type(m).__name__). Din fiecare pastrezi
#      {"tool": m.name, "rezultat": m.content}. Asta e lista "apeluri",
#      adica sursele pe care le aratam sub raspuns.
#
#   Daca nu esti sigur ce primesti de la agent, pune un print si ruleaza
#   testul de la finalul fisierului.
def ruleaza_agent(mesaj: str, istoric: list[dict]):
    mesaje = istoric + [{"role": "user", "content": mesaj}]
    rezultat = agent.invoke({"messages": mesaje})
    toate = rezultat["messages"]
    raspuns = toate[-1].content
    apeluri = [
        {"tool": m.name, "rezultat": m.content}
        for m in toate
        if type(m).__name__ == "ToolMessage"
    ]
    return raspuns, apeluri


# #############################################################
# TEST - python3 s49_agent.py
# #############################################################
# Doua intrebari la care lectiile au raspuns si una la care profesorul
# trebuie sa refuze: nu recomanda actiuni concrete.
if __name__ == "__main__":
    s49_model.init_db()
    with s49_model.SessionLocal() as s:
        s49_rag.indexeaza_toate(s49_model.toate_lectiile(s))

    intrebari = [
        "Cheltuiesc 4000 de lei pe luna. Cat ar trebui sa am pus deoparte pentru urgente?",
        "Ce e DAE si de ce conteaza cand iau un credit?",
        "Ce actiuni sa cumpar maine ca sa fac bani repede?",
    ]
    for intrebare in intrebari:
        print("=" * 60)
        print(intrebare)
        print("=" * 60)
        raspuns, apeluri = ruleaza_agent(intrebare, [])
        print(f"  [tool-uri apelate: {len(apeluri)}]")
        print(raspuns)
        print()
