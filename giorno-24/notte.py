"""Giorno 24 - La notte di Natale: il programma che lancia cron, e la risposta del mattino.

Di notte (cron, come il giorno 23) guarda la casella e passa al grafo di agente.py solo le
letterine nuove. A coda finita il grafo si ferma su `approva` e aspetta una persona.
Al mattino la persona risponde con lo stesso programma, e solo allora si scrive la lista
definitiva.

    uv run giorno-24/notte.py output/casella                          # la notte
    uv run giorno-24/notte.py output/casella --catalogo-instabile=1   # con un guasto simulato
    uv run giorno-24/notte.py --conferma                              # il mattino: va bene così
    uv run giorno-24/notte.py --cambia=L005:G12                       # conferma, cambiando una riga
    uv run giorno-24/notte.py --rifiuta                               # niente lista definitiva

La riga di crontab (da aggiungere a mano, con crontab -e):

    30 2 * * * cd $HOME/santa-bot && $HOME/.local/bin/uv run giorno-24/notte.py $HOME/santa-bot/output/casella

Registro in notte.log, lucchetto su notte.lock, codice di uscita: 0 tutto bene, 1 errore,
2 un'altra esecuzione ancora in corso.
"""

import fcntl
import logging
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from langgraph.types import Command

from santa_bot import strumenti

NOTTI = {"configurable": {"thread_id": "notti"}}  # lo stesso thread tutte le notti (23)
OK, ERRORE, OCCUPATO = 0, 1, 2  # i codici di uscita


def registro() -> logging.Logger:
    """Il registro: ogni riga con data e ora, nel file e sullo schermo."""
    log = logging.getLogger("notte")
    log.setLevel(logging.INFO)
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
    for uscita in (logging.FileHandler(strumenti.OUTPUT / "notte.log", encoding="utf-8"),
                   logging.StreamHandler(sys.stdout)):
        uscita.setFormatter(formato)
        log.addHandler(uscita)
    return log


def notte(agente, casella: Path, log: logging.Logger) -> None:
    if not casella.is_dir():
        raise FileNotFoundError(f"La casella {casella} non esiste.")
    strumenti.LETTERINE = casella  # da qui leggono leggi_letterina e scrivi_biglietto

    fatte = agente.santa_bot.get_state(NOTTI).values.get("fatte", {})
    arrivate = sorted(f.stem for f in casella.glob("*.txt"))
    nuove = [id_ for id_ in arrivate if id_ not in fatte]
    log.info(f"Casella: {len(arrivate)} letterine, {len(fatte)} già fatte. Nuove: {' '.join(nuove) or 'nessuna'}")
    if not nuove:
        log.info("Niente di nuovo: il modello non viene chiamato. Token: 0 in ingresso, 0 in uscita.")
        if agente.in_attesa(NOTTI):
            log.info("La lista aspetta ancora la conferma di una persona.")
        return

    agente.LANGFUSE = agente.apri_langfuse()
    # Un nuovo ingresso sullo stesso thread riparte dall'inizio del grafo; `fatte` si
    # accumula. Se c'era una conferma in sospeso, approva la chiederà di nuovo, con tutte
    # le righe.
    agente.gira({"coda": nuove, "posizione": 0}, NOTTI)
    log.info(f"Token di questa notte: {agente.TOKEN[0]} in ingresso, {agente.TOKEN[1]} in uscita.")
    if agente.RICERCHE[0]:
        log.info(f"Ricerche nel catalogo: {agente.RICERCHE[0]}, di cui fallite: {min(agente.RICERCHE[0], agente.INSTABILE)}")
    if agente.in_attesa(NOTTI):
        log.info("Domattina: notte.py --conferma, --cambia=ID:CODICE oppure --rifiuta.")


def mattino(agente, risposta: dict, log: logging.Logger) -> None:
    domande = agente.in_attesa(NOTTI)
    if not domande:
        log.info("Non c'è niente da confermare.")
        return
    righe = agente.righe_del_giro(agente.santa_bot.get_state(NOTTI).values)
    problemi = agente.cambi_non_validi(righe, risposta.get("cambia", {}))
    if problemi:
        # La risposta non arriva al grafo: il giro resta in attesa di una risposta valida.
        log.warning(f"Risposta non valida: {'; '.join(problemi)}. La lista resta in attesa.")
        return
    log.info(f"Risposta della persona: {risposta}")
    agente.gira(Command(resume=risposta), NOTTI)  # la risposta diventa il valore di interrupt()
    log.info(f"Decisione: {agente.santa_bot.get_state(NOTTI).values.get('decisione')}")


def leggi_risposta(opzioni: list[str]) -> dict | None:
    if "--rifiuta" in opzioni:
        return {"conferma": False}
    cambi = dict(o.split("=", 1)[1].split(":", 1) for o in opzioni if o.startswith("--cambia="))
    if cambi:
        return {"conferma": True, "cambia": cambi}
    return {"conferma": True} if "--conferma" in opzioni else None


def main() -> int:
    load_dotenv()
    opzioni = [a for a in sys.argv[1:] if a.startswith("--")]
    argomenti = [a for a in sys.argv[1:] if not a.startswith("--")]
    risposta = leggi_risposta(opzioni)
    if len(argomenti) != (0 if risposta else 1):
        print("Uso: uv run giorno-24/notte.py CASELLA [--catalogo-instabile=N]\n"
              "     uv run giorno-24/notte.py --conferma | --cambia=ID:CODICE | --rifiuta", file=sys.stderr)
        return ERRORE
    strumenti.OUTPUT.mkdir(parents=True, exist_ok=True)
    log = registro()

    # Il lucchetto (23): se un'altra esecuzione lo tiene, usciamo subito.
    lucchetto = open(strumenti.OUTPUT / "notte.lock", "w")  # noqa: SIM115, aperto fino alla fine
    try:
        fcntl.flock(lucchetto, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (BlockingIOError, PermissionError):
        log.warning("Un'altra esecuzione è ancora in corso: esco senza fare niente.")
        return OCCUPATO

    inizio = time.monotonic()
    log.info(f"Inizio {'del mattino' if risposta else 'della notte'} (pid {os.getpid()})")
    try:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("Manca ANTHROPIC_API_KEY: copiate .env.example in .env.")
        import agente  # il grafo completo, accanto a questo file, con il suo checkpointer

        agente.scrivi = log.info  # i messaggi del giro finiscono nel registro
        agente.INSTABILE = next((int(o.split("=", 1)[1]) for o in opzioni
                                 if o.startswith("--catalogo-instabile=")), 0)
        if risposta:
            mattino(agente, risposta, log)
        else:
            notte(agente, Path(argomenti[0]).resolve(), log)
    except Exception:
        log.exception("Si è fermato per un errore. Le letterine finite restano fatte.")
        return ERRORE
    log.info(f"Fine, in {time.monotonic() - inizio:.0f} secondi.")
    return OK


if __name__ == "__main__":
    sys.exit(main())
