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
uv run giorno-13/agente.py L001
```

Il file `.env` resta sul vostro computer: è escluso da git.

## I giorni

| Giorno | Cartella | Che cosa aggiunge |
|---|---|---|
| 13 | [`giorno-13`](giorno-13/agente.py) | Il ciclo scritto a mano: modello, strumenti, risultati, e di nuovo modello |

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

## Quanto costa

Il modello è Claude Opus 5.5. L'esecuzione qui sopra ha consumato 7.000 token in
ingresso e 559 in uscita: ai prezzi di listino di dicembre 2026 sono circa 4 centesimi di
dollaro. Conviene comunque usare una chiave dedicata, con un limite di spesa basso.

## Licenza

MIT.
