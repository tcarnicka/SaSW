# Listoveda – RAG e-shop s izbovými rastlinami

Semestrálne zadanie 3 (SaSW): lokálny RAG (Retrieval-Augmented Generation) systém
zabalený do webu, ktorý sa tvári ako e-shop s izbovými rastlinami. Katalóg produktov
aj sprievodca výberom sa generujú priamo z ontológie zo zadania 1 a RAG poradca
odpovedá na otázky na základe 11 odborných PDF dokumentov a ontológie.
Všetko beží lokálne cez Ollama, bez cloudových služieb.

![Náhľad aplikácie](docs/screenshot.png)

## Splnenie bodov zadania

| Bod zadania | Kde je splnený |
|---|---|
| 1. Spojazdniť RAG lokálne | Ollama (embeddingy `bge-m3`, generovanie `gemma3:4b`), vlastný index v numpy, `src/ingest.py` + `src/app.py` |
| 2. Pridať ~10 PDF a ontológiu zo zadania 1 | 11 PDF v `data/pdfs/`, ontológia v `data/ontology/listoveda.owx` (doplnená o 16 individuals), verbalizácia v `src/ontology_to_text.py` |
| 3. Appka / web | E-shop Listoveda: katalóg, sprievodca výberom, košík, RAG poradca (`src/app.py` + `static/`) |
| 4. Dokumentácia + obhajoba | Tento README (scenár obhajoby nižšie) + `dokumentacia.docx` |

## Funkcie

- **Katalóg generovaný z ontológie** – 12 rastlín s parametrami (svetlo, minimálna
  teplota, maximálna výška, čeľaď, typ), SVG ikony podľa typu, ilustračné ceny,
  košík, kategórie v menu (všetko, kaktusy a sukulenty, doplnky).
- **Sprievodca výberom rastliny** – zadáš najnižšiu teplotu u teba doma, svetlo
  a maximálnu veľkosť, e-shop odporučí vyhovujúce rastliny. Rozsahy kategórií
  (Otužilá 0–8 °C, Mierna 8–13, Izbová 13–17, Teplomilná 17–25, Miniatúrka až
  Obria rastlina) sa čítajú priamo z ontológie, nič nie je natvrdo v kóde.
- **RAG poradca** – plávajúci chat, pri každej odpovedi sa dajú rozkliknúť zdroje
  (súbor, strana, miera podobnosti). Pripravené demo otázky vrátane testu mimo
  zdrojov, na ktorý poradca korektne odpovie, že informáciu nemá.
- **Ontológia aj PDF v jednom indexe** – axiómy ontológie sa prepíšu na slovenské
  vety (65 blokov vrátane štyroch prehľadových, ktoré odpovedajú na porovnávacie
  otázky naprieč ponukou) a indexujú sa spolu s PDF. Retrieval garantuje
  v kontexte aspoň 2 kúsky z ontológie a 2 z PDF.
- **Rozšírená ontológia** – doplnených 22 individuals (12 exemplárov rastlín,
  6 čeľadí, 4 svetlá) s objektovými aj dátovými vlastnosťami a 5 nových rastlín
  (Zamiokulkas, Filodendron, Echevéria, Opuncia, Nefrolepka) s čeľaďou
  Nephrolepidaceae, takže triedy Paprad a PopinavaRastlina majú konečne príklady.
  Vďaka číselným hodnotám reasoner zaradí individuals do veľkostných a teplotných
  kategórií (napr. monstera1 s výškou 250 cm → ObriaRastlina, s min. teplotou
  15 °C → Izbová).

## Architektúra

```
PDF (data/pdfs) ────────────────────┐
                                    ├─ ingest.py ─► chunks.json + index.npz (bge-m3)
ontológia ─► ontology_to_text.py ─► ontology_facts.txt
                                └─► plants.json (katalóg + kategórie pre web)

otázka ─► app.py: embedding otázky ─► kosínusová podobnosť ─► top 6 kúskov
          (vždy aspoň 2 z ontológie a 2 z PDF)
        ─► prompt s kontextom ─► Ollama (gemma3:4b, teplota 0.2) ─► odpoveď + zdroje
```

Zámerne bez vektorovej databázy a frameworkov typu LangChain: 184 vektorov sa
pohodlne zmestí do jednej numpy matice a vyhľadanie je jeden maticový súčin.
Každý riadok kódu sa dá vysvetliť.

## Spustenie

Prerekvizity: Python 3.10+ a [Ollama](https://ollama.com) (nainštalovaná a spustená).

Prvý raz:

```powershell
py -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
ollama pull bge-m3
ollama pull gemma3:4b
.\.venv\Scripts\python src\ontology_to_text.py
.\.venv\Scripts\python src\ingest.py
```

Potom (a pri každom ďalšom spustení):

```powershell
.\.venv\Scripts\python -m uvicorn app:app --app-dir src --port 8000
```

Web beží na http://localhost:8000 (API dokumentácia na `/docs`). Prvá odpoveď
trvá dlhšie, kým Ollama načíta model do pamäte (až ~40 s), ďalšie trvajú sekundy.

## Štruktúra projektu

```
zadanie3-rag/
├── src/
│   ├── ontology_to_text.py   # OWL/XML → slovenské vety + plants.json
│   ├── ingest.py             # PDF + fakty → chunky → embeddingy → index
│   └── app.py                # FastAPI: /api/plants, /api/stav, /api/ask
├── static/
│   ├── index.html            # e-shop (katalóg, sprievodca, poradca)
│   ├── style.css
│   └── app.js
├── data/
│   ├── ontology/listoveda.owx  # ontológia zo zadania 1 + individuals
│   ├── pdfs/                   # 11 PDF dokumentov
│   └── (generované: ontology_facts.txt, plants.json, chunks.json, index.npz)
├── dokumentacia.docx
└── README.md
```

## API

- `GET /api/plants` – katalóg rastlín a kategórie z ontológie
- `GET /api/stav` – modely, počty kúskov v indexe
- `POST /api/ask` – `{"question": "..."}` → `{"answer", "sources"}`

Nastavenia (modely, TOP_K, veľkosť chunkov) sú konštanty na začiatku
`src/app.py` a `src/ingest.py`.

## PDF zdroje

Voľne dostupné príručky univerzitných extension programov a botanických záhrad:

| Súbor | Zdroj |
|---|---|
| 01_uvm_caring_for_houseplants.pdf | [University of Vermont](https://uvm.edu/d10-files/documents/2024-10/Caring_for_Houseplants.pdf) |
| 02_uwisc_houseplant_care.pdf | [University of Wisconsin Master Gardener](https://mastergardener.extension.wisc.edu/files/2016/01/Houseplant-Care.pdf) |
| 03_wvu_houseplant_guide.pdf | [West Virginia University Extension](https://extension.wvu.edu/files/d/d82924be-5fb5-480d-af6d-b1d0a23c1806/wlg-177-houseplants-digital.pdf) |
| 04_mobot_cactus_succulents.pdf | [Missouri Botanical Garden](https://www.missouribotanicalgarden.org/Portals/0/Gardening/Gardening%20Help/Factsheets/Cactus%20and%20Succulents10.pdf) |
| 05_tagawa_cacti_succulents.pdf | [Tagawa Gardens](https://tagawagardens.com/wp-content/uploads/2022/02/Cacti_and_Succulents.pdf) |
| 06_ucanr_cacti_indoors.pdf | [UC Agriculture and Natural Resources](https://ccfruitandnuts.ucanr.edu/sites/default/files/2025-07/PD-07-12-2025-Advice-for-growing-Cacti-indoors.pdf) |
| 07_uarizona_holiday_cacti.pdf | [University of Arizona Extension](https://www.extension.arizona.edu/sites/default/files/2024-10/HolidayCacti.pdf) |
| 09_ufifas_peace_lily.pdf | [University of Florida IFAS](https://edis.ifas.ufl.edu/publication/EP477/pdf) |
| 10_ufifas_snake_plant.pdf | [University of Florida IFAS](https://sfyl.ifas.ufl.edu/media/sfylifasufledu/santa-rosa/docs/pdfs/demo-garden-5/Snake-Plant-revised.pdf) |
| 11_monstera_deliciosa_guide.pdf | [Plant care guide](https://cdn.shopify.com/s/files/1/0690/6852/1784/files/Monstera_Deliciosa_Guide.pdf) |
| 13_calathea_family_guide.pdf | [Plant care guide](https://cdn.shopify.com/s/files/1/0690/6852/1784/files/Calathea_Family_Guide.pdf) |

## Scenár obhajoby

1. Otvoriť katalóg, ukázať, že parametre kariet (svetlo, teplota, výška, čeľaď)
   pochádzajú z ontológie (`/api/plants`).
2. Sprievodca výberom: zadať 10 °C a rozptýlené svetlo → odporučí Svokrin jazyk,
   s vysvetlením a kategóriami z ontológie.
3. Poradca, pripravené otázky:
   - „Aké svetlo potrebuje monstera a do akej čeľade patrí?" → odpoveď z ontológie
   - „Ako často mám v zime polievať kaktusy?" → odpoveď z PDF (rozkliknúť zdroje)
   - „Ktorá rastlina z ponuky znesie najnižšiu teplotu?" → prehľadový blok ontológie
   - „Napíš mi recept na palacinky." → poradca odmietne, informácia nie je v zdrojoch
4. Ukázať stavový riadok poradcu (184 kúskov, model) a prípadne ontológiu
   v Protégé vrátane individuals a rastlín doplnených v zadaní 3.

Časté otázky:

- **Prečo nie je použitá vektorová databáza?** Pri 171 kúskoch je numpy matica
  jednoduchšia aj rýchlejšia, vyhľadanie je jeden skalárny súčin na riadok.
- **Ako je zapojená ontológia?** Trikrát: verbalizované axiómy v RAG indexe,
  katalóg produktov a kategórie sprievodcu generované z jej tried a rozsahov.
- **Prečo bge-m3?** Je multilingválny, slovenská otázka nájde relevantný text
  aj v anglických PDF (cross-lingual retrieval).
- **Prečo gemma3:4b?** Z porovnania lokálnych modelov (qwen2.5:7b,
  qwen3:4b-instruct) mala jednoznačne najlepšiu slovenčinu. Pomáha aj nízka
  teplota generovania 0.2.
- **Limity:** kvalita slovenčiny závisí od malého lokálneho modelu, poradca nemá
  pamäť konverzácie (každá otázka je samostatná) a nepoužíva OWL reasoner za
  behu, ontológia je zapojená verbalizáciou a exportom kategórií.
