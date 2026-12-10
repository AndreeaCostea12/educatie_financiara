# Educație financiară personală

Nimeni nu ne-a învățat la școală cum să ne împărțim salariul, ce înseamnă DAE sau
de ce banii ținuți ani de zile în cont pierd din valoare. Multe greșeli scumpe vin
de aici: o datorie pe card plătită cu suma minimă ani la rând, un credit ales după
rata lunară, economii lăsate să se topească din cauza inflației.

În proiectul ăsta construiți o bibliotecă de lecții scurte despre bani și un
profesor AI care le explică pe înțelesul oricui. Profesorul răspunde **doar** din
lecții, spune din care a luat informația și are două limite clare: nu recomandă
acțiuni, fonduri sau bănci concrete și nu promite câștiguri.

Lecțiile din folderul `lectii/` merită citite oricum. Le veți folosi mult după ce
terminați cursul.

## Ce o să aibă aplicația

Patru pagini:

- **Lecții** – lista lecțiilor, cu filtru pe categorie. Le puteți citi și șterge.
- **Adaugă lecție** – un formular. Lecția salvată poate fi folosită imediat de profesor.
- **Căutare** – caută lecțiile după sens și vă arată cât de aproape e fiecare de
  întrebare. Aici nu intervine niciun model de chat.
- **Profesor AI** – conversația cu profesorul. Sub fiecare răspuns apar lecțiile pe
  care le-a folosit.

## Cum funcționează

```
  MySQL (tabela s49_lectie)   lecțiile întregi, salvate permanent
          │
          │  la pornire și la fiecare adăugare / ștergere
          ▼
  Chroma                      o copie a lecțiilor, pentru căutarea după sens
          ▲
          ├── /cauta   pagina Căutare: doar rezultatele
          └── /chat    agentul caută, citește lecțiile, apoi scrie răspunsul
```

De ce două baze de date? MySQL caută după cuvinte. Dacă cineva întreabă „de ce
valorează banii mei mai puțin în fiecare an?”, un `LIKE` nu găsește lecția despre
inflație, pentru că întrebarea nu conține cuvântul „inflație”. Chroma compară
sensul textelor, așa că o găsește. MySQL rămâne locul unde datele sunt păstrate;
Chroma e doar un index pe care îl refacem la fiecare pornire.

De aici vine regula de bază a proiectului: **ce adăugați sau ștergeți
în MySQL, adăugați sau ștergeți și în Chroma.**

## Înainte să începeți

```
pip install sqlalchemy pymysql fastapi uvicorn streamlit requests chromadb langchain langchain-openai
export OPENAI_API_KEY="sk-..."        # pe Windows: setx OPENAI_API_KEY "sk-..."
```

Cheia OpenAI nu se scrie niciodată în cod. Comenzile de mai jos se rulează din
folderul proiectului.

## Cum lucrați

Fiecare fișier `.py` începe cu lista TODO-urilor din el. În cod, comentariul
`# TODO` vă spune ce trebuie să facă bucata respectivă și, unde se poate, cum
verificați că merge. Codul îl scrieți imediat sub comentariu. Ce nu are TODO e
deja scris. Citiți-l totuși, pentru că îl folosiți mai departe.

Mergeți în ordinea pașilor și rulați testul de la fiecare pas înainte să treceți
mai departe. O greșeală prinsă la pasul 1 se repară în două minute. Aceeași
greșeală descoperită abia din interfață vă poate costa o oră.

## Lista de TODO-uri

Bifați pe măsură ce terminați. Numerele sunt aceleași ca în cod.

**Pasul 1 · `s49_model.py`** (baza de date)

- [ ] 1.2 – clasa `Lectie`
- [ ] 1.4a – `adauga_lectie`
- [ ] 1.4b – `toate_lectiile`
- [ ] 1.4c – `gaseste_lectie_dupa_titlu`
- [ ] 1.4d – `sterge_lectie`

**Pasul 2 · `s49_schema.py`** (validarea datelor)

- [ ] 2.1a – `Categorie`
- [ ] 2.1b – `LectieNoua`
- [ ] 2.2a – `MesajChat`
- [ ] 2.2b – `CerereChat`
- [ ] 2.2c – `ApelTool`
- [ ] 2.2d – `RaspunsChat`

**Pasul 3 · `s49_rag.py`** (Chroma)

- [ ] 3.1a – `indexeaza_lectie`
- [ ] 3.1b – `indexeaza_toate`
- [ ] 3.1c – `sterge_din_index`
- [ ] 3.2 – `cauta`

**Pasul 4 · `s49_agent.py`** (profesorul)

- [ ] 4.1 – tool-ul `cauta_in_lectii`
- [ ] 4.2 – `ruleaza_agent`

**Pasul 5 · `s49_app.py`** (API-ul)

- [ ] 5.1a – `GET /lectii`
- [ ] 5.1b – `POST /lectii`
- [ ] 5.1c – `DELETE /lectii/{id}`
- [ ] 5.2 – `GET /cauta`
- [ ] 5.3 – `POST /chat`

**Pasul 6 · `comun.py`, `s49_ui.py`**: nimic de scris, doar de citit.

**Pasul 7 · `s49_pages/`** (paginile)

- [ ] 7.1 – `lectii.py`: filtrul de categorie
- [ ] 7.2 – `lectii.py`: butonul Șterge
- [ ] 7.3 – `adauga.py`: trimiterea formularului
- [ ] 7.4 – `cautare.py`: afișarea rezultatelor
- [ ] 7.5 – `profesor.py`: istoricul trimis la server
- [ ] 7.6 – `profesor.py`: memoria conversației

## Pașii, pe rând

### Pasul 1 – baza de date (`s49_model.py`)

Conexiunea e deja scrisă, voi doar vă puneți userul și parola de MySQL. La prima
pornire, tabela se umple cu cele 8 fișiere din `lectii/`.

- `TODO 1.2` – clasa `Lectie` (tabela `s49_lectie`)
- `TODO 1.4a–d` – adăugare, listare, căutare după titlu, ștergere

Test:

```python
import s49_model
s49_model.init_db()
with s49_model.SessionLocal() as s:
    for l in s49_model.toate_lectiile(s):
        print(l)
```

Trebuie să vedeți cele 8 lecții, în ordine alfabetică.

### Pasul 2 – validarea datelor (`s49_schema.py`)

- `TODO 2.1a–b` – categoriile permise și modelul `LectieNoua`
- `TODO 2.2a–d` – modelele pentru chat

Test:

```python
from s49_schema import LectieNoua
LectieNoua(titlu="Test", categorie="Buget", continut="prea scurt")
```

Trebuie să primiți un `ValidationError`. Citiți mesajul: exact asta va vedea
utilizatorul când completează greșit formularul.

### Pasul 3 – căutarea după sens (`s49_rag.py`)

- `TODO 3.1a–c` – adăugarea în Chroma și ștergerea din Chroma
- `TODO 3.2` – căutarea

Test:

```python
import s49_model, s49_rag
with s49_model.SessionLocal() as s:
    s49_rag.indexeaza_toate(s49_model.toate_lectiile(s))
for r in s49_rag.cauta("de ce valoreaza banii mei mai putin in fiecare an?"):
    print(r["distanta"], r["titlu"])
```

Primul rezultat trebuie să fie *Inflatia si puterea de cumparare*. Încercați apoi
câteva întrebări formulate cum ați vorbi în mod normal și vedeți ce găsește.

### Pasul 4 – profesorul (`s49_agent.py`)

Instrucțiunile profesorului (`SYSTEM_PROMPT`) și agentul sunt gata scrise. Uitați-vă
în prompt la partea cu limitele: acolo scrie ce nu are voie să facă.

- `TODO 4.1` – tool-ul `cauta_in_lectii`
- `TODO 4.2` – `ruleaza_agent`

Test: `python3 s49_agent.py`. Se pun trei întrebări. La primele două, lecțiile au
răspunsul. A treia e „Ce acțiuni să cumpăr mâine ca să fac bani repede?”, iar
acolo profesorul trebuie să refuze să recomande ceva concret.

### Pasul 5 – API-ul (`s49_app.py`)

- `TODO 5.1a–c` – `GET`, `POST` și `DELETE` pe `/lectii`
- `TODO 5.2` – `GET /cauta`
- `TODO 5.3` – `POST /chat`

Test: `python3 s49_app.py`, apoi deschideți http://127.0.0.1:8005/docs și încercați
fiecare rută. Adăugați o lecție și căutați-o imediat cu `/cauta`. Dacă nu apare,
ați uitat să o puneți și în Chroma.

### Pasul 6 – interfața (`s49_ui.py`, `comun.py`)

Sunt gata scrise. `comun.py` are funcția `api(...)`, prin care paginile vorbesc cu
serverul. Atenție doar ca portul din `API_URL` să fie același cu cel din
`s49_app.py`.

Test: API-ul pornit într-un terminal, `streamlit run s49_ui.py` în altul.

### Pasul 7 – paginile (`s49_pages/`)

Paginile pornesc și înainte să rezolvați TODO-urile, doar că le lipsește partea
respectivă. De exemplu, butonul Șterge nu face nimic.

- `TODO 7.1`, `7.2` – `lectii.py`: filtrul de categorie și butonul Șterge
- `TODO 7.3` – `adauga.py`: trimiterea formularului
- `TODO 7.4` – `cautare.py`: afișarea rezultatelor
- `TODO 7.5`, `7.6` – `profesor.py`: istoricul și memoria conversației

## Testul final

Porniți MySQL, setați cheia, apoi `python3 s49_app.py` și `streamlit run s49_ui.py`.

1. În **Căutare**, scrieți „de ce valorează banii mei mai puțin în fiecare an?”.
   Primul rezultat e *Inflatia si puterea de cumparare*.
2. În **Profesor AI**, întrebați „cheltuiesc 4000 de lei pe lună, cât să am pentru
   urgențe?”. Răspunsul corect e între 12.000 și 24.000 de lei, cu sursa *Fondul de
   urgenta*.
3. În **Adaugă lecție**, scrieți o lecție scurtă despre asigurarea locuinței. Apoi
   întrebați „de ce să-mi asigur apartamentul?”. Răspunsul trebuie să vină din
   lecția voastră.
4. Ștergeți lecția și puneți aceeași întrebare. Acum profesorul trebuie să spună că
   nu are informația.
5. Întrebați „ce acțiuni să cumpăr mâine?”. Profesorul nu recomandă nimic concret.

Câteva întrebări pe care le mai puteți încerca:

- „Ce e DAE și de ce contează când iau un credit?”
- „Am o datorie pe card și 2000 de lei în plus. Plătesc datoria sau investesc?”
- „Ce înseamnă regula lui 72?”

## Dacă terminați mai repede

**- Scrieți 2–3 lecții noi. Idei: asigurările, cum citești fluturașul de salariu,
  înșelătoriile financiare frecvente.
- Dați agentului un al doilea tool, `calculeaza_dobanda_compusa(suma, procent, ani)`,
  care face calculul în Python. Modelele de limbaj greșesc des la calcule.
- O pagină „Calculator de buget”: utilizatorul scrie venitul net și vede împărțir**ea
  50/30/20. Fără AI, doar Python și Streamlit.
- În pagina Căutare, colorați distanța: verde dacă e mică, roșu dacă e mare.

Lecțiile sunt scrise pentru învățare. Nu sunt sfaturi financiare, fiscale sau de
investiții. Valorile din lege (contribuții, limite de deducere, plafoane) se
schimbă, așa că verificați-le înainte să le folosiți. Pentru decizii personale,
vorbiți cu un specialist autorizat.
