# Santa-bot

Un agente AI costruito un pezzo al giorno, dal 13 al 24 dicembre, per le pillole di
[Avvento AI](https://advent-calendar-ai.pages.dev).

Santa-bot evade le letterine di Natale: legge una letterina, cerca nel catalogo un regalo
adatto restando nel budget e scrive l'esito nella bozza della lista di consegna. Sotto il
costume è lo schema di qualunque agente che evade richieste, come ordini o ticket.

## Come provarlo

Servono [uv](https://docs.astral.sh/uv/) e una chiave API di Anthropic.

```bash
git clone https://github.com/MrCrix/santa-bot.git
cd santa-bot
uv sync                      # installa le dipendenze, nelle versioni fissate in uv.lock
cp .env.example .env         # poi scrivete la vostra chiave in .env
uv run giorno-13/agente.py L001   # il ciclo scritto a mano
uv run giorno-14/agente.py L001   # lo stesso agente, con LangChain
```

Il file `.env` resta sul vostro computer: è escluso da git.

## I giorni

| Giorno | Cartella | Che cosa aggiunge |
|---|---|---|
| 13 | [`giorno-13`](giorno-13/agente.py) | Il ciclo scritto a mano: modello, strumenti, risultati, e di nuovo modello |
| 14 | [`giorno-14`](giorno-14/agente.py) | Lo stesso agente con LangChain: il ciclo lo fa `create_agent` |

Ogni giorno ha la sua cartella. Il codice condiviso sta in `src/santa_bot`:
[`strumenti.py`](src/santa_bot/strumenti.py) contiene i tre strumenti, che restano gli
stessi per tutto il percorso.

## I dati

- `dati/letterine/`: una letterina per file, il nome del file è il suo identificativo.
- `dati/catalogo.csv`: i regali disponibili, con codice e prezzo.
- `output/bozza-lista.json`: la bozza che scrive l'agente. La lista definitiva la conferma
  una persona.

## Che cosa si vede quando gira

```text
Passo 1
  -> leggi_letterina({'id_letterina': 'L001'})
     Caro Babbo Natale, [...] Per Natale vorrei tanto un trenino. [...]

Passo 2
  -> cerca_nel_catalogo({'testo': 'trenino'})
     Nessun regalo trovato per «trenino».

Passo 3
  -> cerca_nel_catalogo({'testo': 'treno'})
     G01 | Treno a vapore in legno | giochi | 24.90 euro

Passo 4
  -> scrivi_lista({'id_letterina': 'L001', 'bambino': 'Giulia', 'esito': 'regalo', 'codice_regalo': 'G01', ...})
     Bozza aggiornata: L001 -> Treno a vapore in legno. Letterine in bozza: 1. Totale 24.90 euro su 100.00 di budget.

Passo 5
  Santa-bot: Giulia, 7 anni, chiedeva un trenino: cercando «trenino» non ho trovato niente,
  con «treno» ho trovato G01 Treno a vapore in legno (24,90 €) e l'ho aggiunto alla bozza
  come regalo. [...]

Finito al passo 5 (end_turn).
Token: 7000 in ingresso, 559 in uscita.
```

È un'esecuzione vera, dell'11 dicembre 2026. Il modello non è deterministico: i passi
possono cambiare da una volta all'altra.

## Giorno 13 e giorno 14 a confronto

Stessa letterina, stessi strumenti, stesso modello, stesse istruzioni e stesso tetto di
dieci passi. Cambia chi scrive il ciclo.

| | Giorno 13, a mano | Giorno 14, LangChain |
|---|---|---|
| Descrizione degli strumenti | Scritta a mano, 36 righe | Ricavata da nome, parametri e docstring delle funzioni |
| Ciclo, lista dei messaggi, esecuzione degli strumenti | Scritti a mano | `create_agent` |
| Tetto ai passi | `for passo in range(1, MAX_PASSI + 1)` | `ModelCallLimitMiddleware(run_limit=MAX_PASSI)` |
| Errori degli strumenti | `try`/`except` nel nostro codice | `ToolErrorMiddleware` |
| Righe del file | 141 | 101 |
| Pacchetti installati | 17 | 45 (28 in più) |
| Passi su L001 | 5 | 5 |
| Token su L001 | 7.000 in ingresso, 559 in uscita | 6.810 in ingresso, 497 in uscita |
| Costo su L001 | circa 4 centesimi di dollaro | circa 4 centesimi di dollaro |

L'esecuzione del giorno 14 è del 12 dicembre 2026 e ha fatto gli stessi passi di quella
del 13: letterina, «trenino» a vuoto, «treno», bozza, riassunto. Il framework toglie il
codice di contorno, ma le chiamate al modello restano quelle, e con loro il costo.

## Quanto costa

Il modello è Claude Opus 5.5. L'esecuzione qui sopra ha consumato 7.000 token in
ingresso e 559 in uscita: ai prezzi di listino di dicembre 2026 sono circa 4 centesimi di
dollaro. Con LangChain la spesa è la stessa (6.810 token in ingresso e 497 in uscita).
Conviene comunque usare una chiave dedicata, con un limite di spesa basso.

## Licenza

MIT.
