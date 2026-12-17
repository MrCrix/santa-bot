"""Gli strumenti di Santa-bot: funzioni Python normali, senza niente di "AI".

I primi tre restano gli stessi dal giorno 13 in poi: cambia solo chi li chiama.
Il quarto, scrivi_biglietto, arriva il giorno 16 insieme alla skill del biglietto.
Dal giorno 17 la bozza accetta anche l'esito "sospetta", che scrive il grafo.
"""

import csv
import json
import os
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
LETTERINE = RADICE / "dati" / "letterine"
CATALOGO = RADICE / "dati" / "catalogo.csv"
# La cartella dei file scritti da Santa-bot; SANTA_BOT_OUTPUT la sposta altrove.
OUTPUT = Path(os.environ.get("SANTA_BOT_OUTPUT") or RADICE / "output")
BOZZA = OUTPUT / "bozza-lista.json"
BIGLIETTI = OUTPUT / "biglietti"

BUDGET = 100.00  # euro, per tutte le letterine insieme
ESITI = ("regalo", "non_si_puo", "sospetta")  # "sospetta" dal giorno 17


def _catalogo() -> list[dict]:
    with CATALOGO.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _bozza() -> dict:
    return json.loads(BOZZA.read_text(encoding="utf-8")) if BOZZA.exists() else {}


def prezzo_di_catalogo(codice: str) -> float | None:
    """Il prezzo di un regalo, letto dal catalogo. None se il codice non esiste."""
    regalo = next((r for r in _catalogo() if r["codice"] == codice), None)
    return float(regalo["prezzo"]) if regalo else None


def speso_in_bozza(tranne: str = "") -> float:
    """Quanto è già assegnato nella bozza, senza contare la letterina `tranne`."""
    return sum(r.get("prezzo", 0) for id_, r in _bozza().items() if id_ != tranne)


def leggi_letterina(id_letterina: str) -> str:
    """Restituisce il testo di una letterina."""
    file = LETTERINE / f"{id_letterina}.txt"
    if not file.exists():
        raise ValueError(f"Non esiste nessuna letterina {id_letterina}.")
    return file.read_text(encoding="utf-8")


def cerca_nel_catalogo(testo: str) -> str:
    """Cerca le parole di `testo` nel nome e nella categoria dei regali."""
    parole = [p for p in testo.lower().split() if len(p) > 2]
    trovati = [
        f"{r['codice']} | {r['nome']} | {r['categoria']} | {r['prezzo']} euro"
        for r in _catalogo()
        if any(p in f"{r['nome']} {r['categoria']}".lower() for p in parole)
    ]
    return "\n".join(trovati) if trovati else f"Nessun regalo trovato per «{testo}»."


def scrivi_lista(
    id_letterina: str, bambino: str, esito: str, codice_regalo: str = "", nota: str = ""
) -> str:
    """Scrive l'esito di una letterina nella bozza della lista di consegna.

    Una riga per letterina: riscrivere la stessa letterina sostituisce la riga.
    Il prezzo si legge dal catalogo, non lo decide chi chiama.
    """
    if esito not in ESITI:
        raise ValueError(f"Esito non valido: usa uno tra {', '.join(ESITI)}.")
    riga = {"bambino": bambino, "esito": esito, "nota": nota}
    if esito == "regalo":
        regalo = next((r for r in _catalogo() if r["codice"] == codice_regalo), None)
        if regalo is None:
            raise ValueError(f"Il codice «{codice_regalo}» non è nel catalogo.")
        riga |= {
            "codice_regalo": regalo["codice"],
            "regalo": regalo["nome"],
            "prezzo": float(regalo["prezzo"]),
        }
    bozza = _bozza() | {id_letterina: riga}
    BOZZA.parent.mkdir(parents=True, exist_ok=True)
    BOZZA.write_text(json.dumps(bozza, ensure_ascii=False, indent=2), encoding="utf-8")
    totale = sum(r.get("prezzo", 0) for r in bozza.values())
    return (
        f"Bozza aggiornata: {id_letterina} -> {riga.get('regalo', esito)}. "
        f"Letterine in bozza: {len(bozza)}. Totale {totale:.2f} euro su {BUDGET:.2f} di budget."
    )


def scrivi_biglietto(id_letterina: str, testo: str) -> str:
    """Salva il biglietto di auguri per una letterina (dal giorno 16)."""
    if not (LETTERINE / f"{id_letterina}.txt").exists():
        raise ValueError(f"Non esiste nessuna letterina {id_letterina}.")
    BIGLIETTI.mkdir(parents=True, exist_ok=True)
    (BIGLIETTI / f"{id_letterina}.txt").write_text(testo.strip() + "\n", encoding="utf-8")
    return f"Biglietto salvato per {id_letterina} ({len(testo.split())} parole)."
