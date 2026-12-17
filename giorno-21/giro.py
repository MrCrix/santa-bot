"""Giorno 21 - Il giro del giorno 18, con il salvataggio nella cartella di output.

È il grafo del giorno 18, importato così com'è. L'unica differenza: il checkpointer
scrive in giri.sqlite dentro la cartella di output (SANTA_BOT_OUTPUT), così ogni caso
delle eval ha la sua bozza e i suoi salvataggi, e parte da zero.

Lo lancia eval.py, un processo per caso. Si può anche lanciare a mano:

    SANTA_BOT_OUTPUT=output/prova uv run giorno-21/giro.py giro-1 L001 L002
"""

import importlib.util
import sqlite3
import sys
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

from santa_bot import strumenti

# Il file del giorno 18 si chiama agente.py, in una cartella con il trattino: lo carichiamo dal percorso.
FILE_18 = Path(__file__).resolve().parents[1] / "giorno-18" / "agente.py"
spec = importlib.util.spec_from_file_location("giorno18", FILE_18)
giorno18 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(giorno18)

# Stesso grafo, compilato con un checkpointer nella cartella di questo caso.
strumenti.OUTPUT.mkdir(parents=True, exist_ok=True)
memoria = SqliteSaver(sqlite3.connect(strumenti.OUTPUT / "giri.sqlite", check_same_thread=False))
giorno18.giro_letterine = giorno18.grafo.compile(checkpointer=memoria)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Uso: uv run giorno-21/giro.py NOME_GIRO [LETTERINE...]")
    giorno18.gira(sys.argv[1], sys.argv[2:])
