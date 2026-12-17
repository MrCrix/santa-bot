"""Giorno 24 - Le eval del giorno 21, così come sono, sull'agente completo.

Stessi cinque casi e stessi quattro controlli di giorno-21/eval.py. Cambia solo il giro
che gira su ogni caso: invece del grafo del giorno 18, giorno-24/agente.py. Ogni caso si
ferma su `approva`, in attesa di conferma: i controlli guardano la bozza.

    uv run giorno-24/eval.py                   # tutti e cinque i casi
    uv run giorno-24/eval.py trappola budget   # solo alcuni

È l'unico file del giorno 24 che usa un'altra cartella: le eval devono restare quelle,
perché il confronto con il giorno 21 abbia senso.
"""

import importlib.util
import os
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("eval21", QUI.parent / "giorno-21" / "eval.py")
eval21 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eval21)
eval21.GIRO = QUI / "agente.py"  # l'unica differenza

if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Manca la chiave: copiate .env.example in .env e scriveteci ANTHROPIC_API_KEY.")
    scelti = sys.argv[1:] or list(eval21.CASI)
    esiti = {}
    for nome in scelti:
        print(f"Caso {nome}: {' '.join(eval21.CASI[nome]['coda'])} ...", flush=True)
        esiti[nome] = eval21.esegui(nome, eval21.CASI[nome])
        for controllo, (ok, dettaglio) in esiti[nome]["risultati"].items():
            if ok is not None:
                print(f"  {eval21.simbolo(ok):4} {controllo}: {dettaglio}")

    print()
    print(f"{'caso':15}" + "".join(f"{c:10}" for c in eval21.CONTROLLI) + "token (ingresso/uscita)")
    for nome, e in esiti.items():
        celle = "".join(f"{eval21.simbolo(ok):10}" for ok, _ in e["risultati"].values())
        print(f"{nome:15}{celle}{e['token'][0]}/{e['token'][1]}")
    superati = sum(all(ok is not False for ok, _ in e["risultati"].values()) for e in esiti.values())
    token_in = sum(e["token"][0] for e in esiti.values())
    token_out = sum(e["token"][1] for e in esiti.values())
    print(f"\nCasi superati: {superati} su {len(esiti)}. Token in tutto: {token_in} in ingresso, {token_out} in uscita.")
    sys.exit(0 if superati == len(esiti) else 1)
