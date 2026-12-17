"""Giorno 22 - Ritentare è sicuro solo se il passo è idempotente. Senza modello: zero token.

Un grafo con un solo nodo, che scrive il treno di Giulia (L001, G01) nella bozza e poi,
al primo tentativo, si ferma perché il catalogo non risponde (simulato). La retry policy
rilancia il nodo, che quindi scrive due volte. Lo stesso esperimento con due scritture:

- per id: `scrivi_lista` di Santa-bot, una riga per letterina, riscriverla la sostituisce;
- in coda: una scrittura che aggiunge una riga in fondo a ogni chiamata.

    uv run giorno-22/doppione.py

I file vanno in una sottocartella a parte, prova-doppione, per non toccare la bozza vera.
"""

import json
import os
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
CARTELLA = Path(os.environ.get("SANTA_BOT_OUTPUT") or RADICE / "output") / "prova-doppione"
os.environ["SANTA_BOT_OUTPUT"] = str(CARTELLA)  # prima di importare strumenti

from langgraph.graph import END, START, StateGraph  # noqa: E402
from langgraph.runtime import Runtime  # noqa: E402
from langgraph.types import RetryPolicy  # noqa: E402
from typing_extensions import TypedDict  # noqa: E402

from santa_bot.strumenti import BOZZA, prezzo_di_catalogo, scrivi_lista  # noqa: E402

CODA = CARTELLA / "lista-in-coda.json"


class CatalogoNonRisponde(ConnectionError):
    """Il catalogo non ha risposto. Qui è un guasto simulato."""


def aggiungi_in_coda(id_letterina: str, bambino: str, codice_regalo: str) -> None:
    """La scrittura NON idempotente: ogni chiamata aggiunge una riga."""
    righe = json.loads(CODA.read_text(encoding="utf-8")) if CODA.exists() else []
    righe.append({"id": id_letterina, "bambino": bambino, "codice_regalo": codice_regalo,
                  "prezzo": prezzo_di_catalogo(codice_regalo)})
    CODA.write_text(json.dumps(righe, ensure_ascii=False, indent=2), encoding="utf-8")


class Stato(TypedDict):
    modo: str


def assegna(stato: Stato, runtime: Runtime) -> Stato:
    tentativo = runtime.execution_info.node_attempt
    if stato["modo"] == "per id":
        scrivi_lista("L001", "Giulia", "regalo", codice_regalo="G01")
    else:
        aggiungi_in_coda("L001", "Giulia", "G01")
    print(f"  tentativo {tentativo}: scritto L001 -> G01")
    if tentativo == 1:
        print("  tentativo 1: il catalogo non risponde, DOPO la scrittura (simulato)")
        raise CatalogoNonRisponde("il catalogo non risponde (simulato)")
    return {}


grafo = StateGraph(Stato)
grafo.add_node(assegna, retry_policy=RetryPolicy(max_attempts=3, initial_interval=0.1,
                                                  retry_on=CatalogoNonRisponde))
grafo.add_edge(START, "assegna")
grafo.add_edge("assegna", END)
prova = grafo.compile()

if __name__ == "__main__":
    CARTELLA.mkdir(parents=True, exist_ok=True)
    BOZZA.unlink(missing_ok=True)
    CODA.unlink(missing_ok=True)

    print("Scrittura per id (scrivi_lista):")
    prova.invoke({"modo": "per id"})
    bozza = json.loads(BOZZA.read_text(encoding="utf-8"))
    righe = [id_ for id_ in bozza if id_ == "L001"]
    totale = sum(r.get("prezzo", 0) for r in bozza.values())
    print(f"  bozza: {len(righe)} riga per L001, totale {totale:.2f} euro\n")

    print("Scrittura in coda (aggiunge una riga):")
    prova.invoke({"modo": "in coda"})
    coda = json.loads(CODA.read_text(encoding="utf-8"))
    righe = [r for r in coda if r["id"] == "L001"]
    totale = sum(r["prezzo"] for r in coda)
    print(f"  lista: {len(righe)} righe per L001, totale {totale:.2f} euro")
