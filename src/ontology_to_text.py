# -*- coding: utf-8 -*-
"""Prevod ontológie (OWL/XML) na slovenské vety, ktoré sa dajú indexovať v RAG-u.

Prečíta data/ontology/listoveda.owx, pozbiera labely a axiómy a zapíše:
  - data/ontology_facts.txt – jeden blok viet na každý pojem (pre RAG index)
  - data/plants.json – štruktúrované údaje rastlín (pre katalóg e-shopu)
"""
import json
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ONTOLOGY_FILE = BASE / "data" / "ontology" / "listoveda.owx"
OUTPUT_FILE = BASE / "data" / "ontology_facts.txt"
PLANTS_FILE = BASE / "data" / "plants.json"

# pekné slovenské názvy pre zobrazenie v e-shope
DISPLAY = {
    "Lopatkovec": "Lopatkovec",
    "Mamilaria": "Mamilária",
    "VianocnyKaktus": "Vianočný kaktus",
    "Monstera": "Monstera",
    "Tucnolist": "Tučnolist",
    "SvokrinJazyk": "Svokrin jazyk",
    "Kalatea": "Kalatea",
    "Tien": "tieň",
    "Polotien": "polotieň",
    "PriameSlnko": "priame slnko",
    "RozptyleneSvetlo": "rozptýlené svetlo",
    "Kaktus": "kaktus",
    "Sukulent": "sukulent",
    "ListovaRastlina": "listová rastlina",
    "KvitnucaRastlina": "kvitnúca rastlina",
    "PopinavaRastlina": "popínavá rastlina",
    "Paprad": "papraď",
    "Echeveria": "Echevéria",
    "Otuzila": "Otužilá",
    "Mierna": "Mierna",
    "Izbova": "Izbová",
    "Teplomilna": "Teplomilná",
    "Miniaturka": "Miniatúrka",
    "MalaRastlina": "Malá rastlina",
    "StrednaRastlina": "Stredná rastlina",
    "VelkaRastlina": "Veľká rastlina",
    "ObriaRastlina": "Obria rastlina",
}

OWL = "{http://www.w3.org/2002/07/owl#}"

# ako sa jednotlivé vlastnosti čítajú vo vete
VERBS = {
    "patriDoCelade": "patrí do čeľade",
    "potrebujeSvetlo": "potrebuje svetlo",
    "preferujeSvetlo": "preferuje svetlo",
    "kombinujeSaS": "sa dá kombinovať s",
    "jePribuznaS": "je príbuzná s",
    "obsahujeRastlinu": "obsahuje rastlinu",
    "maPriklad": "má príklad",
    "zahrnaTyp": "zahŕňa typ",
    "jeTypu": "je typu",
    "jeTypickyPreCelad": "je typický pre čeľaď",
    "vyhovujeRastline": "vyhovuje rastline",
    "vyhovujeTypu": "vyhovuje typu",
}

DATA_PROPS = {
    "maxVyska": ("maximálna výška", "cm"),
    "minTeplota": ("minimálna vhodná teplota", "°C"),
    "latinskyNazov": ("latinský názov", ""),
}


def local_name(iri: str) -> str:
    return iri.rstrip("/").split("/")[-1].split("#")[-1]


def data_sentence(subject: str, prop: str, value: str) -> str:
    pname, unit = DATA_PROPS.get(prop, (prop, ""))
    suffix = f" {unit}" if unit else ""
    return f"{subject}: {pname} je {value}{suffix}."


def main():
    tree = ET.parse(ONTOLOGY_FILE)
    root = tree.getroot()

    # labely entít (rdfs:label)
    labels = {}
    for ann in root.findall(f"{OWL}AnnotationAssertion"):
        prop = ann.find(f"{OWL}AnnotationProperty")
        if prop is None or prop.get("abbreviatedIRI") != "rdfs:label":
            continue
        iri = ann.find(f"{OWL}IRI")
        lit = ann.find(f"{OWL}Literal")
        if iri is not None and lit is not None:
            labels[iri.text] = lit.text

    def name(el) -> str:
        return labels.get(el.get("IRI"), local_name(el.get("IRI", "?")))

    # fakty zoskupené podľa subjektu
    facts = defaultdict(list)
    # štruktúrované údaje tried pre katalóg (plní sa pri prechode axiómami)
    info = defaultdict(dict)
    # kategórie definované číselným rozsahom a druhy svetla (pre sprievodcu výberom)
    ranges = {"minTeplota": [], "maxVyska": []}
    svetla = []

    def add(subject: str, sentence: str):
        facts[subject].append(sentence)

    # hierarchia tried a obmedzenia (SubClassOf)
    for ax in root.findall(f"{OWL}SubClassOf"):
        children = list(ax)
        sub, sup = children[0], children[1]
        a = name(sub)
        if sup.tag == f"{OWL}Class":
            add(a, f"{a} je podtrieda triedy {name(sup)}.")
            if name(sup) == "Svetlo":
                svetla.append(DISPLAY.get(a, a))
        elif sup.tag in (f"{OWL}ObjectSomeValuesFrom", f"{OWL}ObjectAllValuesFrom"):
            prop, cls = list(sup)[0], list(sup)[1]
            verb = VERBS.get(name(prop), name(prop))
            iba = "iba " if sup.tag == f"{OWL}ObjectAllValuesFrom" else ""
            add(a, f"{a} {verb} {iba}{name(cls)}.")
            if name(prop) in ("potrebujeSvetlo", "patriDoCelade", "jeTypu"):
                info[a][name(prop)] = name(cls)
        elif sup.tag == f"{OWL}DataHasValue":
            prop, lit = list(sup)[0], list(sup)[1]
            add(a, data_sentence(a, name(prop), lit.text))
            info[a][name(prop)] = lit.text

    # kategórie definované číselným rozsahom (EquivalentClasses)
    for ax in root.findall(f"{OWL}EquivalentClasses"):
        children = list(ax)
        if children[0].tag != f"{OWL}Class":
            continue
        a = name(children[0])
        inter = children[1]
        if inter.tag != f"{OWL}ObjectIntersectionOf":
            continue
        prop_name, lo, hi = None, None, None
        for some in inter.findall(f"{OWL}DataSomeValuesFrom"):
            prop = some.find(f"{OWL}DataProperty")
            prop_name = name(prop)
            for facet in some.iter(f"{OWL}FacetRestriction"):
                value = facet.find(f"{OWL}Literal").text
                if facet.get("facet").endswith("minInclusive"):
                    lo = value
                else:
                    hi = value
        if prop_name:
            pname, unit = DATA_PROPS.get(prop_name, (prop_name, ""))
            add(a, f"{a} je kategória, kde {pname} je od {lo} do {hi} {unit}.")
            if prop_name in ranges:
                ranges[prop_name].append(
                    {"id": a, "nazov": DISPLAY.get(a, a), "od": int(lo), "do": int(hi)})

    # individuals – konkrétne exempláre
    for ax in root.findall(f"{OWL}ClassAssertion"):
        cls, ind = list(ax)[0], list(ax)[1]
        add(name(ind), f"{name(ind)} je konkrétny exemplár (individual) triedy {name(cls)}.")

    for ax in root.findall(f"{OWL}ObjectPropertyAssertion"):
        prop, s, o = list(ax)[0], list(ax)[1], list(ax)[2]
        verb = VERBS.get(name(prop), name(prop))
        add(name(s), f"{name(s)} {verb} {name(o)}.")

    for ax in root.findall(f"{OWL}DataPropertyAssertion"):
        prop, s, lit = list(ax)[0], list(ax)[1], list(ax)[2]
        add(name(s), data_sentence(name(s), name(prop), lit.text))

    # katalóg pre e-shop – rastlina je trieda, ktorá má latinský názov
    for key in ranges:
        ranges[key].sort(key=lambda r: r["od"])

    def kategoria(prop: str, value: int) -> str:
        for r in ranges[prop]:
            if r["od"] <= value < r["do"]:
                return r["nazov"]
        return ""

    plants = []
    for label in sorted(info):
        d = info[label]
        if "latinskyNazov" not in d:
            continue
        max_vyska = int(d.get("maxVyska", 0))
        min_teplota = int(d.get("minTeplota", 0))
        plants.append({
            "id": label,
            "nazov": DISPLAY.get(label, label),
            "latinsky": d["latinskyNazov"],
            "maxVyska": max_vyska,
            "minTeplota": min_teplota,
            "svetlo": DISPLAY.get(d.get("potrebujeSvetlo", ""), d.get("potrebujeSvetlo", "")),
            "celad": d.get("patriDoCelade", ""),
            "typ": DISPLAY.get(d.get("jeTypu", ""), d.get("jeTypu", "")),
            "kategoriaVyska": kategoria("maxVyska", max_vyska),
            "kategoriaTeplota": kategoria("minTeplota", min_teplota),
        })

    catalog = {
        "rastliny": plants,
        "kategorie": {
            "teplota": ranges["minTeplota"],
            "vyska": ranges["maxVyska"],
            "svetlo": sorted(svetla),
        },
    }
    PLANTS_FILE.write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Zapísaných {len(plants)} rastlín a {sum(len(v) for v in ranges.values())} kategórií do {PLANTS_FILE}")

    # prehľadové bloky – odpovedajú na porovnávacie otázky naprieč celou ponukou
    podla_teploty = sorted(plants, key=lambda p: p["minTeplota"])
    facts["_prehlad_teplota"].append(
        "Prehľad rastlín podľa minimálnej vhodnej teploty (od najodolnejšej): "
        + ", ".join(f"{p['nazov']} znesie od {p['minTeplota']} °C" for p in podla_teploty) + ". "
        + f"Najnižšiu teplotu znesie {podla_teploty[0]['nazov']}, "
        + f"najteplomilnejšia je {podla_teploty[-1]['nazov']}.")
    podla_vysky = sorted(plants, key=lambda p: p["maxVyska"])
    facts["_prehlad_vyska"].append(
        "Prehľad rastlín podľa maximálnej výšky: "
        + ", ".join(f"{p['nazov']} dorastá do {p['maxVyska']} cm" for p in podla_vysky) + ". "
        + f"Najmenšia rastlina v ponuke je {podla_vysky[0]['nazov']}, "
        + f"najväčšia je {podla_vysky[-1]['nazov']}.")
    podla_svetla = defaultdict(list)
    for p in plants:
        podla_svetla[p["svetlo"]].append(p["nazov"])
    facts["_prehlad_svetlo"].append(
        "Prehľad rastlín podľa svetla: "
        + ", ".join(f"{svetlo} potrebuje {' a '.join(mena)}"
                    for svetlo, mena in sorted(podla_svetla.items())) + ".")
    podla_typu = defaultdict(list)
    for p in plants:
        podla_typu[p["typ"]].append(p["nazov"])
    facts["_prehlad_typ"].append(
        "Prehľad ponuky podľa typu rastliny: "
        + ", ".join(f"{typ}: {' a '.join(mena)}"
                    for typ, mena in sorted(podla_typu.items())) + ".")

    # zápis – jeden blok na subjekt, bloky oddelené prázdnym riadkom
    blocks = ["\n".join(facts[subject]) for subject in sorted(facts)]
    OUTPUT_FILE.write_text("\n\n".join(blocks), encoding="utf-8")
    print(f"Zapísaných {len(blocks)} blokov faktov do {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
