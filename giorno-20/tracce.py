"""Giorno 20 - Che cosa dicono le tracce di un giro.

Legge da Langfuse le osservazioni della sessione con il nome del giro e, per ogni
letterina, conta chiamate al modello, token e costo. Il costo lo calcola Langfuse dai
token e dal nome del modello. Accanto mette il prezzo del regalo, preso dalla bozza:
sono due conti diversi. Il costo del modello lo paga chi fa girare l'agente; il budget
dei regali è una regola di Santa-bot.

    uv run giorno-20/tracce.py giro-1
"""

import json
import sys
from collections import defaultdict

from dotenv import load_dotenv
from langfuse import get_client

from santa_bot.strumenti import BOZZA, BUDGET

load_dotenv()


def osservazioni(langfuse, nome_giro: str) -> list:
    """Tutte le osservazioni della sessione, pagina per pagina."""
    tutte, cursore = [], None
    while True:
        pagina = langfuse.api.observations.get_many(
            session_id=nome_giro, fields="basic,usage,model,trace_context", limit=1000, cursor=cursore
        )
        tutte += pagina.data
        cursore = pagina.meta.cursor
        if not cursore:
            return tutte


def euro(valore: float) -> str:
    return f"{valore:.2f}".replace(".", ",")


def main(nome_giro: str) -> None:
    langfuse = get_client()
    try:
        lista = osservazioni(langfuse, nome_giro)
    except Exception as errore:
        sys.exit(f"Langfuse non risponde ({type(errore).__name__}): è acceso, e le chiavi sono nel file .env?")
    if not lista:
        sys.exit(f"Nessuna traccia per la sessione {nome_giro}. "
                 "Langfuse impiega qualche secondo a registrarle: riprovate tra poco.")

    bozza = json.loads(BOZZA.read_text(encoding="utf-8")) if BOZZA.exists() else {}
    per_letterina = defaultdict(lambda: {"osservazioni": 0, "chiamate": 0, "in": 0, "out": 0, "costo": 0.0})
    modelli, senza_prezzo = set(), set()
    for o in lista:
        r = per_letterina[o.trace_name or o.trace_id]
        r["osservazioni"] += 1
        if o.type != "GENERATION":
            continue
        r["chiamate"] += 1
        uso = o.usage_details or {}
        r["in"] += uso.get("input", 0)
        r["out"] += uso.get("output", 0)
        modelli.add(o.model)
        if o.total_cost:
            r["costo"] += o.total_cost
        else:
            senza_prezzo.add(o.model)

    print(f"Sessione {nome_giro}: {len(per_letterina)} tracce, {len(lista)} osservazioni")
    totale_modello = totale_regali = 0.0
    for id_, r in sorted(per_letterina.items()):
        riga = bozza.get(id_, {})
        regalo = (f"regalo {riga['regalo']}, {euro(riga['prezzo'])} euro di budget"
                  if "prezzo" in riga else f"{riga.get('esito', 'nessuna riga')}, 0 euro di budget")
        print(f"  {id_}: {r['chiamate']} chiamate al modello, {r['osservazioni']} osservazioni, "
              f"{r['in']} token in ingresso, {r['out']} in uscita, {r['costo']:.4f} dollari "
              f"| {regalo}")
        totale_modello += r["costo"]
        totale_regali += riga.get("prezzo", 0)
    print(f"Modello: {', '.join(sorted(m or '?' for m in modelli))}")
    print(f"Costo del modello, calcolato da Langfuse: {totale_modello:.4f} dollari.")
    print(f"Regali in bozza: {euro(totale_regali)} euro su {euro(BUDGET)} di budget.")
    if senza_prezzo:
        print(f"Attenzione: nessun costo per {', '.join(sorted(m or '?' for m in senza_prezzo))}. "
              "Langfuse non ne conosce il prezzo: aggiungetelo in Project Settings > Models.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: uv run giorno-20/tracce.py NOME_GIRO")
    main(sys.argv[1])
