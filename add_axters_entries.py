#!/usr/bin/env python3
"""Append the newly identified ambiguous lemmata (scraped from ensie.nl) to
axters_5_lemmata.json, used by terminology_plan.py --axters."""
import json
from pathlib import Path

PATH = Path("axters-vanzon/axters_5_lemmata.json")

new_entries = [
    {
        "lemma": "ira",
        "kopregel_nl": ["gramschap", "toorn"],
        "senses": [
            {
                "sense_id": "ira.1",
                "omschrijving": "gramschap, toorn; heftige opwelling van de zinnelijke streefkracht",
                "weergaven_axters": ["gramschap", "toorn"],
                "uitdrukkingen": [
                    {"la": "ira bona", "nl": ["rechtmatige toorn"]},
                    {"la": "ira cordis", "nl": ["innerlijke toorn"]},
                    {"la": "ira fellea", "nl": ["bittere toorn"]},
                    {"la": "ira imperfecta", "nl": ["onvolmaakte gramschap"]},
                    {"la": "ira inordinata", "nl": ["ongeregelde gramschap"]},
                    {"la": "ira mala", "nl": ["onrechtmatige gramschap"]},
                    {"la": "ira ordinata", "nl": ["geregelde toorn"]},
                ],
                "voorbeelden": [],
            }
        ],
        "observaties_claude": [
            "Bronvermeldingen bij Axters: 'POTTERS V, 18' en 'QUAADVLIET I, 91'.",
            "Overgenomen van ensie.nl/scholastiek-lexicon/ira op 2026-12-02.",
        ],
    },
    {
        "lemma": "satisfactio",
        "kopregel_nl": ["voldoening", "genoegdoening"],
        "senses": [
            {
                "sense_id": "satisfactio.1",
                "omschrijving": "voldoening, genoegdoening",
                "weergaven_axters": ["voldoening", "genoegdoening"],
                "uitdrukkingen": [
                    {"la": "satisfactio condigna", "nl": ["gelijkwaardige voldoening"]},
                    {"la": "satisfactio congrua", "nl": ["billijke genoegdoening"]},
                    {"la": "satisfactio extrasacramentalis", "nl": ["buitensakramentelijke voldoening"]},
                    {"la": "satisfactio medicinalis", "nl": ["genezende genoegdoening"]},
                    {"la": "satisfactio sacramentalis", "nl": ["sakramentelijke genoegdoening"]},
                    {"la": "satisfactio sufficiens", "nl": ["toereikende genoegdoening"]},
                    {"la": "satisfactio vicaria", "nl": ["plaatsvervangende voldoening"]},
                ],
                "voorbeelden": [],
            }
        ],
        "observaties_claude": [
            "Bronvermeldingen: 'POTTERS VI, 318'; 'JANSSENS, Het mysterie der verlossing' 65 en 14.",
            "Overgenomen van ensie.nl/scholastiek-lexicon/satisfactio op 2026-12-02.",
        ],
    },
    {
        "lemma": "luxuria",
        "kopregel_nl": ["onkuischheid", "ontucht"],
        "senses": [
            {
                "sense_id": "luxuria.1",
                "omschrijving": "onkuischheid, ontucht",
                "weergaven_axters": ["onkuischheid", "ontucht"],
                "uitdrukkingen": [
                    {"la": "luxuria completa", "nl": ["volkomen onkuischheid"]},
                    {"la": "luxuria consummata contra naturam", "nl": ["tegennatuurlijke onkuischheid"]},
                    {"la": "luxuria consummata iuxta naturam", "nl": ["op natuurlijke wijze voltooide onkuischheid"]},
                    {"la": "luxuria externa", "nl": ["uitwendige onkuischheid"]},
                    {"la": "luxuria imperfecta", "nl": ["onvolkomen onkuischheid"]},
                    {"la": "luxuria in sensu lato", "nl": ["oneigenlijke onkuischheid"]},
                    {"la": "luxuria incohata", "nl": ["aanvankelijke onkuischheid"]},
                    {"la": "luxuria incompleta", "nl": ["onvolkomen onkuischheid"]},
                    {"la": "luxuria interna", "nl": ["innerlijke onkuischheid"]},
                    {"la": "luxuria sacrilega", "nl": ["heiligschendende onkuischheid"]},
                    {"la": "luxuria stricte dicta", "nl": ["eigenlijke onkuischheid"]},
                ],
                "voorbeelden": [],
            }
        ],
        "observaties_claude": [
            "Overgenomen van ensie.nl/scholastiek-lexicon/luxuria op 2026-12-02.",
        ],
    },
    {
        "lemma": "irascibilis",
        "kopregel_nl": ["toornig", "weerstrevend", "toornige kracht", "weerstreefvermogen"],
        "senses": [
            {
                "sense_id": "irascibilis.1",
                "omschrijving": "toornig, weerstrevend (bijvoeglijk naamwoord; 'bvl. nw.')",
                "weergaven_axters": ["toornig", "weerstrevend"],
                "uitdrukkingen": [],
                "voorbeelden": [],
            },
            {
                "sense_id": "irascibilis.2",
                "omschrijving": "toornige kracht, weerstreefvermogen (zelfstandig naamwoord; 'zst. nw.')",
                "weergaven_axters": ["toornige kracht", "weerstreefvermogen"],
                "uitdrukkingen": [],
                "voorbeelden": [
                    {
                        "la": "Irascibilis ... est quasi propugnatrix concupiscibilis.",
                        "nl": "Het weerstreefvermogen is als de verdediger van het begeervermogen.",
                        "bron_la": "Thomas, Commentaar op De anima, lect. 14",
                        "gebruikt_woord": "weerstreefvermogen",
                    }
                ],
            },
        ],
        "observaties_claude": [
            "Overgenomen van ensie.nl/scholastiek-lexicon/irascibilis op 2026-12-02.",
        ],
    },
    {
        "lemma": "pietas",
        "kopregel_nl": ["hoogachting", "eerbiedige voorkomendheid", "gave van godsvrucht"],
        "senses": [
            {
                "sense_id": "pietas.1",
                "omschrijving": "hoogachting, eerbiedige voorkomendheid (plichtsbetrachting jegens God, ouders en vaderland)",
                "weergaven_axters": ["hoogachting", "eerbiedige voorkomendheid"],
                "uitdrukkingen": [
                    {"la": "pietas filialis", "nl": ["kinderlijke liefde en hulde piëteit"]},
                ],
                "voorbeelden": [],
            },
            {
                "sense_id": "pietas.2",
                "omschrijving": "gave van godsvrucht (als gave van de Heilige Geest)",
                "weergaven_axters": ["gave van godsvrucht"],
                "uitdrukkingen": [],
                "voorbeelden": [],
            },
        ],
        "observaties_claude": [
            "OCR 'pietas fïlialis' gelezen als 'pietas filialis'. Bronvermeldingen: 'QUAADVLIET II, 105'; 'POTTERS IV, 142'.",
            "De run heeft zowel 'pietas' als 'pietas1'; 'pietas1' resolvet via de vorm 'pietas' naar deze ingang.",
            "Overgenomen van ensie.nl/scholastiek-lexicon/pietas op 2026-12-02.",
        ],
    },
    {
        "lemma": "humilitas",
        "kopregel_nl": ["ootmoed", "nederigheid"],
        "senses": [
            {
                "sense_id": "humilitas.1",
                "omschrijving": "ootmoed, nederigheid",
                "weergaven_axters": ["ootmoed", "nederigheid"],
                "uitdrukkingen": [],
                "voorbeelden": [],
            }
        ],
        "observaties_claude": [
            "Overgenomen van ensie.nl/scholastiek-lexicon/humilitas op 2026-12-02.",
        ],
    },
    {
        "lemma": "salus",
        "kopregel_nl": ["heil", "zaligheid"],
        "senses": [
            {
                "sense_id": "salus.1",
                "omschrijving": "heil, zaligheid",
                "weergaven_axters": ["heil", "zaligheid"],
                "uitdrukkingen": [],
                "voorbeelden": [],
            }
        ],
        "observaties_claude": [
            "Overgenomen van ensie.nl/scholastiek-lexicon/salus op 2026-12-02.",
        ],
    },
    {
        "lemma": "localis",
        "kopregel_nl": ["plaatselijk", "ruimtelijk"],
        "senses": [
            {
                "sense_id": "localis.1",
                "omschrijving": "plaatselijk, ruimtelijk",
                "weergaven_axters": ["plaatselijk", "ruimtelijk"],
                "uitdrukkingen": [],
                "voorbeelden": [],
            }
        ],
        "observaties_claude": [
            "De run heeft het lemma 'local'; dit resolvet via de vorm 'localis' naar deze ingang.",
            "Overgenomen van ensie.nl/scholastiek-lexicon/localis op 2026-12-02.",
        ],
    },
    {
        "lemma": "rectitudo",
        "kopregel_nl": ["rechtgeordendheid", "rechtgeaardheid", "rechtschapenheid"],
        "senses": [
            {
                "sense_id": "rectitudo.1",
                "omschrijving": "rechtgeordendheid",
                "weergaven_axters": ["rechtgeordendheid"],
                "uitdrukkingen": [],
                "voorbeelden": [],
            },
            {
                "sense_id": "rectitudo.2",
                "omschrijving": "rechtgeaardheid, rechtschapenheid",
                "weergaven_axters": ["rechtgeaardheid", "rechtschapenheid"],
                "uitdrukkingen": [],
                "voorbeelden": [],
            },
        ],
        "observaties_claude": [
            "OCR 'Rcchtgeordendheid' gelezen als 'Rechtgeordendheid'.",
            "Overgenomen van ensie.nl/scholastiek-lexicon/rectitudo op 2026-12-02.",
        ],
    },
    {
        "lemma": "patientia",
        "kopregel_nl": ["geduld", "lijdzaamheid"],
        "senses": [
            {
                "sense_id": "patientia.1",
                "omschrijving": "geduld, lijdzaamheid",
                "weergaven_axters": ["geduld", "lijdzaamheid"],
                "uitdrukkingen": [],
                "voorbeelden": [
                    {
                        "la": "Patientia dicitur esse radix et custos omnium virtutum, non quasi directe eas causando et conservando, sed solum removendo prohibens.",
                        "nl": "Geduld heet de wortel en schuts van alle deugden, niet dat het die voortbrengt en in stand houdt, maar het verwijdert de hinderpalen.",
                        "bron_la": "Thomas, Summa theologiae II-II, q. 136, a. 2, ad 3",
                        "gebruikt_woord": "geduld",
                    }
                ],
            }
        ],
        "observaties_claude": [
            "Bronvermelding: 'POTTERS V, 128'.",
            "Overgenomen van ensie.nl/scholastiek-lexicon/patientia op 2026-12-02.",
        ],
    },
    {
        "lemma": "incorruptibilis",
        "kopregel_nl": ["onverderfelijk", "onvergankelijk"],
        "senses": [
            {
                "sense_id": "incorruptibilis.1",
                "omschrijving": "onverderfelijk, onvergankelijk (tegengesteld aan corruptibilis, verderfelijk)",
                "weergaven_axters": ["onverderfelijk", "onvergankelijk"],
                "uitdrukkingen": [],
                "voorbeelden": [
                    {
                        "la": "Incorruptibile est prius corruptibili et natura et tempore.",
                        "nl": "Het onvergankelijke komt én in natuurlijk opzicht én in tijdsopzicht voor het vergankelijke.",
                        "bron_la": "Thomas, Commentaar op de Fysica VIII, lect. 19, n. 6",
                        "gebruikt_woord": "onvergankelijk",
                        "controle": "OCR 'opdicht' gelezen als 'opzicht'",
                    }
                ],
            }
        ],
        "observaties_claude": [
            "Overgenomen van ensie.nl/scholastiek-lexicon/incorruptibilis op 2026-12-02.",
        ],
    },
]


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    entries = data["entries"]
    existing = {e["lemma"] for e in entries}
    added = []
    for entry in new_entries:
        if entry["lemma"] in existing:
            print(f"skip existing: {entry['lemma']}")
            continue
        entries.append(entry)
        existing.add(entry["lemma"])
        added.append(entry["lemma"])
    data["_meta"]["aanvulling_ensie_20261202"] = (
        "Toegevoegd na run-complete: lemmata uit "
        "inter-batch-lemmata-disambiguation.reviewed.csv, geschraapt van "
        "ensie.nl/scholastiek-lexicon op 2026-12-02. Latijn en Nederlands "
        "volgen de OCR van Axters (1937)."
    )
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("added:", added)
    print("total entries:", len(entries))


if __name__ == "__main__":
    main()
