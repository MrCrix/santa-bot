"""Giorno 23 - Santa-bot gira da solo, ogni notte, sulle letterine nuove.

Questo è il programma che lancia cron, una volta per notte. Guarda la casella delle
letterine, la confronta con le letterine già fatte nelle notti precedenti e passa al grafo
del giorno 18 solo quelle nuove. Se non ce ne sono esce subito: niente modello, zero token.

    uv run giorno-23/notte.py output/casella

Chi ricorda le letterine già fatte? Il checkpointer del giorno 18. Tutte le notti usano lo
stesso thread_id, "notti": il campo `fatte` dello stato si accumula da una notte all'altra,
e il programma lo legge prima di chiamare il modello.

La riga di crontab (questo programma non la installa: si aggiunge a mano, con crontab -e).
Ogni notte alle 2:30, con i percorsi completi: cron non parte dal vostro terminale, e il
suo ambiente è ridotto all'osso.

    30 2 * * * cd $HOME/santa-bot && $HOME/.local/bin/uv run giorno-23/notte.py $HOME/santa-bot/output/casella

Un programma lanciato da cron nessuno lo guarda, e allora deve fare tre cose da solo:
- scrivere un registro: notte.log, nella cartella output;
- non partire due volte insieme: un lucchetto su notte.lock;
- dire com'è andata con il codice di uscita: 0 tutto bene, 1 errore, 2 un'altra notte
  ancora in corso.
"""

import fcntl
import logging
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from santa_bot import strumenti

NOTTI = "notti"  # il thread_id: lo stesso tutte le notti, così `fatte` si accumula
OK, ERRORE, OCCUPATO = 0, 1, 2  # i codici di uscita


def registro() -> logging.Logger:
    """Il registro della notte: ogni riga con data e ora, nel file e sullo schermo."""
    log = logging.getLogger("notte")
    log.setLevel(logging.INFO)
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
    for uscita in (logging.FileHandler(strumenti.OUTPUT / "notte.log", encoding="utf-8"),
                   logging.StreamHandler(sys.stdout)):
        uscita.setFormatter(formato)
        log.addHandler(uscita)
    return log


def notte(casella: Path, log: logging.Logger) -> None:
    if not casella.is_dir():
        raise FileNotFoundError(f"La casella {casella} non esiste.")
    strumenti.LETTERINE = casella  # da qui leggono leggi_letterina e scrivi_biglietto

    import agente  # il grafo del giorno 18, con il suo checkpointer

    config = {"configurable": {"thread_id": NOTTI}}
    fatte = agente.giro_letterine.get_state(config).values.get("fatte", {})
    arrivate = sorted(f.stem for f in casella.glob("*.txt"))
    nuove = [id_ for id_ in arrivate if id_ not in fatte]
    log.info(f"Casella: {len(arrivate)} letterine, {len(fatte)} già fatte. "
             f"Nuove: {' '.join(nuove) or 'nessuna'}")
    if not nuove:
        log.info("Niente di nuovo: il modello non viene chiamato. Token: 0 in ingresso, 0 in uscita.")
        return

    # Nuovo ingresso sullo stesso thread: LangGraph lo applica allo stato salvato e riparte
    # dall'inizio del grafo. `fatte` non si azzera (il suo reducer unisce i dizionari).
    # Se una notte si era fermata a metà, la letterina interrotta non è in `fatte`:
    # stanotte è di nuovo tra le nuove, e si rifà.
    attuale = ""
    for aggiornamento in agente.giro_letterine.stream(
        {"coda": nuove, "posizione": 0}, config, stream_mode="updates", durability="sync"
    ):
        for nodo, cambi in aggiornamento.items():
            if nodo == "prossima":
                attuale = cambi["attuale"]
            elif nodo == "smista":
                log.info(f"  {attuale}: {cambi['categoria']}")
            elif cambi and "fatte" in cambi:
                for id_, esito in cambi["fatte"].items():
                    log.info(f"  {id_}: {nodo} -> {esito}")
    log.info(f"Token di questa notte: {agente.TOKEN[0]} in ingresso, {agente.TOKEN[1]} in uscita.")


def main() -> int:
    load_dotenv()  # legge ANTHROPIC_API_KEY dal file .env
    if len(sys.argv) != 2:
        print("Uso: uv run giorno-23/notte.py CARTELLA_DELLE_LETTERINE", file=sys.stderr)
        return ERRORE
    strumenti.OUTPUT.mkdir(parents=True, exist_ok=True)
    log = registro()

    # Il lucchetto: flock su un file. Se un'altra notte lo tiene ancora, usciamo subito.
    # Lo libera il sistema operativo quando il processo finisce, anche se si spegne di colpo:
    # non resta mai un lucchetto "dimenticato".
    lucchetto = open(strumenti.OUTPUT / "notte.lock", "w")  # noqa: SIM115, aperto fino alla fine
    try:
        fcntl.flock(lucchetto, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (BlockingIOError, PermissionError):  # EAGAIN o EACCES, secondo il sistema
        log.warning("Un'altra notte è ancora in corso: esco senza fare niente.")
        return OCCUPATO

    inizio = time.monotonic()
    log.info(f"Inizio della notte (pid {os.getpid()}), casella {sys.argv[1]}")
    try:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("Manca ANTHROPIC_API_KEY: copiate .env.example in .env.")
        notte(Path(sys.argv[1]).resolve(), log)
    except Exception:
        log.exception("La notte si è fermata per un errore. Le letterine finite restano fatte.")
        return ERRORE
    log.info(f"Fine della notte, in {time.monotonic() - inizio:.0f} secondi.")
    return OK


if __name__ == "__main__":
    sys.exit(main())
