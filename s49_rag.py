# s49_rag.py - cautarea dupa sens, cu Chroma  (README: Pasul 3)
#
# De ce ne trebuie: cineva intreaba
#   "de ce valoreaza banii mei mai putin in fiecare an?"
# iar lectia potrivita se numeste "Inflatia si puterea de cumparare".
# Cuvantul "inflatie" nu apare in intrebare, asa ca un LIKE nu gaseste nimic.
#
# Chroma transforma fiecare text intr-un embedding, adica o lista de numere
# care descrie sensul textului. Doua texte despre acelasi lucru ajung la
# numere apropiate, chiar daca folosesc alte cuvinte.
#
#   MySQL   lectiile intregi, pastrate permanent
#   Chroma  o copie pentru cautare, tinuta in memorie si refacuta din
#           MySQL la fiecare pornire a serverului
#
# De facut:
#   TODO 3.1a   indexeaza_lectie
#   TODO 3.1b   indexeaza_toate
#   TODO 3.1c   sterge_din_index
#   TODO 3.2    cauta
#
# Cine foloseste functiile de aici:
#   s49_app.py    la pornire: indexeaza_toate
#                 POST /lectii: indexeaza_lectie
#                 DELETE /lectii/{id}: sterge_din_index
#                 GET /cauta: cauta
#   s49_agent.py  tool-ul cauta_in_lectii: cauta

import chromadb
from chromadb.utils import embedding_functions


# #############################################################
# PARTEA 0 - COLECTIA  (gata scrisa)
# #############################################################
# O colectie Chroma e ceva ca o tabela. Ii dam functia de embedding o
# singura data, aici; apoi Chroma o apeleaza singura la add() si la
# query(), asa ca noi trimitem doar text.
#
# api_key_env_var e NUMELE variabilei de mediu, nu cheia.
functie_embedding = embedding_functions.OpenAIEmbeddingFunction(
    api_key_env_var="OPENAI_API_KEY",
    model_name="text-embedding-3-small",
)

client = chromadb.Client()   # doar in memorie - dispare la oprirea serverului
colectie = client.create_collection(
    name="s49_lectii",
    embedding_function=functie_embedding,
)


# #############################################################
# PARTEA 1 - INDEXAREA  (README: Pasul 3)
# #############################################################
# O lectie care e in MySQL, dar nu e in Chroma, nu va fi gasita niciodata
# de profesor. De aici regula proiectului: orice adaugare sau stergere
# se face in ambele locuri.


# TODO 3.1a - indexeaza_lectie(lectie)
#   Pune o lectie in Chroma:
#     colectie.add(ids=[...], documents=[...], metadatas=[...])
#
#     ids        id-ul din MySQL, transformat in text (Chroma vrea str).
#                Dupa acelasi id o stergem mai tarziu.
#     documents  continutul. Din el se calculeaza embedding-ul.
#     metadatas  {"titlu": ...}. Nu conteaza la cautare, dar ne spune ce am
#                gasit, ca profesorul sa poata cita sursa.
#
#   Toate trei sunt liste, pentru ca add() poate primi mai multe lectii
#   deodata. Noi trimitem cate una.
def indexeaza_lectie(lectie):
    colectie.add(
        ids=[str(lectie.id)],
        documents=[lectie.continut],
        metadatas=[{"titlu": lectie.titlu}],
    )


# TODO 3.1b - indexeaza_toate(lectii)
#   La pornire colectia e goala. Primesti toate lectiile din MySQL si le
#   pui pe rand in Chroma, cu functia de mai sus.
#
#   La final afisezi cate sunt, ca sa vezi in terminal ca a mers:
#     Index RAG: 8 lectii.
#   colectie.count() iti da numarul.
def indexeaza_toate(lectii):
    for lectie in lectii:
        indexeaza_lectie(lectie)
    print(f"Index RAG: {colectie.count()} lectii.")


# TODO 3.1c - sterge_din_index(lectie_id)
#   Scoate lectia din Chroma: colectie.delete(ids=[...])
#
#   Atentie: id-ul a fost salvat ca text. Daca trimiti un int, Chroma nu da
#   nicio eroare, dar nici nu sterge nimic. Lectia ramane in index si
#   profesorul o sa o citeze si dupa ce ai sters-o.
def sterge_din_index(lectie_id):
    colectie.delete(ids=[str(lectie_id)])


# #############################################################
# PARTEA 2 - CAUTAREA  (README: Pasul 3)
# #############################################################
# Asta e partea de Retrieval din RAG: gasim lectiile, iar profesorul
# isi scrie raspunsul doar pe baza lor.


# TODO 3.2 - cauta(intrebare, n_rezultate=2)
#   Intoarce cele mai apropiate n_rezultate lectii, ca lista de dictionare:
#     [{"titlu": "Inflatia si puterea de cumparare", "text": "...", "distanta": 0.58}, ...]
#   Cu cat distanta e mai mica, cu atat lectia e mai potrivita.
#
#     rezultat = colectie.query(query_texts=[intrebare], n_results=n_rezultate)
#
#   Chroma intoarce liste de liste, cate una pentru fiecare intrebare
#   trimisa. Noi trimitem o singura intrebare, deci iei elementul [0]:
#     rezultat["documents"][0]   textele
#     rezultat["metadatas"][0]   dictionarele {"titlu": ...}
#     rezultat["distances"][0]   distantele
#   Pe aceeasi pozitie i, in toate trei listele, e aceeasi lectie.
#
#   Rotunjeste distanta la 3 zecimale, se citeste mai usor in pagina.
#
#   Verifica: la "de ce valoreaza banii mei mai putin in fiecare an?"
#   primul rezultat trebuie sa fie "Inflatia si puterea de cumparare".
def cauta(intrebare, n_rezultate=2):
    rezultat = colectie.query(query_texts=[intrebare], n_results=n_rezultate)
    documente = rezultat["documents"][0]
    metadate = rezultat["metadatas"][0]
    distante = rezultat["distances"][0]
    rezultate = []
    for i in range(len(documente)):
        rezultate.append({"titlu": metadate[i]["titlu"],
                          "text": documente[i],
                          "distanta": round(distante[i], 3)})
    return rezultate