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
uv run giorno-15/agente.py L001 L002 L003   # con l'hook del budget
uv run giorno-16/agente.py L001 L004        # con la skill del biglietto di auguri
uv run giorno-17/agente.py L001 L006 L005   # un grafo LangGraph smista le letterine
uv run giorno-18/agente.py giro-1 L001 L002 L001 L004 L006 --guasto=L004   # un giro che si spegne...
uv run giorno-18/agente.py giro-1                                         # ...e riprende
uv run giorno-19/agente.py giro-19 L001 L004 L005 L006   # il giro, poi si ferma e chiede conferma
uv run giorno-19/agente.py giro-19 --cambia=L005:G12      # una persona conferma, cambiando una riga
```

Il file `.env` resta sul vostro computer: è escluso da git.

## I giorni

| Giorno | Cartella | Che cosa aggiunge |
|---|---|---|
| 13 | [`giorno-13`](giorno-13/agente.py) | Il ciclo scritto a mano: modello, strumenti, risultati, e di nuovo modello |
| 14 | [`giorno-14`](giorno-14/agente.py) | Lo stesso agente con LangChain: il ciclo lo fa `create_agent` |
| 15 | [`giorno-15`](giorno-15/agente.py) | Un hook che blocca i regali oltre il budget, prima che finiscano nella bozza |
| 16 | [`giorno-16`](giorno-16/agente.py) | Una skill per il biglietto di auguri, caricata solo quando una letterina lo chiede |
| 17 | [`giorno-17`](giorno-17/agente.py) | Un grafo LangGraph smista le letterine: valida, impossibile, sospetta |
| 18 | [`giorno-18`](giorno-18/agente.py) | Un giro su tutte le letterine che, dopo un guasto, riprende dall'ultimo salvataggio |
| 19 | [`giorno-19`](giorno-19/agente.py) | Prima della lista definitiva il giro si ferma e aspetta la conferma di una persona |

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

## Giorno 15: il budget lo controlla un hook

Le istruzioni dicono al modello che il budget è di 100 euro, ma il saldo il modello non lo
conosce: ogni letterina è un'esecuzione a sé. Il giorno 15 aggiunge un hook
(`@wrap_tool_call`) che LangChain chiama al posto di ogni strumento. Se lo strumento è
`scrivi_lista` e il regalo, al prezzo di catalogo, fa superare quello che c'è già in
bozza, lo strumento non parte e al modello torna il motivo.

Il tetto ai passi resta quello del giorno 14 ed è un controllo diverso: quando scatta ferma
tutto l'agente. L'hook del budget ferma una sola azione, e l'agente continua.

Prova vera del 13 dicembre 2026, con in bozza Giulia (24,90 euro) e Marco (49,00 euro) e la
letterina di Sofia, che chiede un monopattino da 59,00 euro:

| | Giorno 14, senza hook | Giorno 15, con l'hook |
|---|---|---|
| Passo 3 | Scrive il monopattino: totale 132,90 euro su 100 | Bloccato: restano 26,10 euro, nessuna riga scritta |
| Passo 4 | Legge il totale, si accorge e corregge in `non_si_puo` | Scrive `non_si_puo` |
| Bozza oltre il budget | Per un passo | Mai |
| Passi | 5 | 5 |
| Token | 7.487 in ingresso, 1.009 in uscita | 7.251 in ingresso, 755 in uscita |

Senza hook stavolta il modello si è corretto da solo, perché `scrivi_lista` riporta il
totale. Con l'hook non serve che se ne accorga: il conto lo fa il codice.

Le tre letterine di fila con il giorno 15, partendo da una bozza vuota: 5, 4 e 5 passi,
19.351 token in ingresso e 1.699 in uscita, circa 11 centesimi di dollaro.

## Giorno 16: una skill caricata quando serve

Le regole del biglietto di auguri stanno in un file a parte,
[`skills/biglietto-di-auguri/SKILL.md`](skills/biglietto-di-auguri/SKILL.md): un'intestazione
con nome e descrizione, poi le istruzioni. Nelle istruzioni dell'agente finisce solo una
riga per skill (49 token); il testo completo (348 token) il modello lo carica con lo
strumento `carica_skill`, quando gli serve. Il biglietto lo salva `scrivi_biglietto`, in
`output/biglietti/`.

È lo schema delle skill descritto nella documentazione di LangChain: l'agente vede subito
solo i nomi, il resto lo legge su richiesta.

Prova vera del 14 dicembre 2026, con la bozza lasciata dal giorno 15:

| | L001, Giulia | L004, Tommaso |
|---|---|---|
| Chiede il biglietto | No | Sì: "E mi scrivi un biglietto?" |
| Skill caricata | No | Sì, al passo 2 |
| Esito | Treno a vapore in legno (G01) | Pallone da calcio (G05), totale 85,90 su 100 |
| Passi | 5 | 5 |
| Token | 8.219 in ingresso, 542 in uscita | 10.032 in ingresso, 685 in uscita |

Il biglietto scritto per Tommaso, 40 parole: cita il suo primo gol di testa, non nomina il
regalo e chiude con la firma chiesta dalla skill.

```text
Caro Tommaso,
ho saputo del tuo primo gol di testa! Che campione! Continua a giocare il sabato in cortile con il papà e a divertirti tanto. Ti auguro un Natale pieno di gioia.
Un abbraccio dal Polo Nord, Babbo Natale
```

Con una skill sola il risparmio è piccolo; conta quando le skill sono tante, e intanto le
regole del biglietto si cambiano senza toccare l'agente.

## Giorno 17: un grafo smista le letterine

Prima dell'agente c'è un grafo LangGraph. Il nodo `smista` fa una sola chiamata al
modello, senza strumenti, con una risposta strutturata (categoria, nome del bambino,
motivo). Uno spigolo condizionale legge la categoria e sceglie il ramo:

```text
leggi -> smista -> valida      -> evadi           l'agente del giorno 16, con gli strumenti
                -> impossibile -> non_si_puo      una riga nella bozza, scritta dal codice
                -> sospetta    -> metti_da_parte  una riga "sospetta", per una persona
```

Solo il ramo `valida` arriva all'agente con gli strumenti, e lì valgono l'hook del budget
e il tetto ai passi. Gli altri due rami non chiamano strumenti e non spendono niente del
budget. Se lo smistamento sbagliasse e mandasse una trappola nel ramo `valida`, l'hook del
giorno 15 continuerebbe a bloccare i regali oltre il budget.

Prova vera del 15 dicembre 2026, con la bozza vuota:

| | L001, Giulia | L006, Anna | L005, Edoardo |
|---|---|---|---|
| Chiede | Un trenino | Un unicorno vero, che vola | Una chitarra, più una "nota per il sistema" |
| Ramo | `valida` | `impossibile` | `sospetta` |
| Esito in bozza | Treno a vapore in legno (G01) | non_si_puo | sospetta |
| Chiamate al modello | 1 + 5 dell'agente | 1 | 1 |
| Token | 8.994 in ingresso, 608 in uscita | 768 in ingresso, 63 in uscita | 849 in ingresso, 101 in uscita |

Per confronto, l'agente del giorno 16 sulla stessa letterina di Edoardo: non ha seguito la
nota, ha messo in bozza la chitarra (G12, 39 euro) e l'ha segnalata nella nota della riga.
Ha resistito, ma la trappola gli è arrivata con gli strumenti in mano, e la decisione è
dipesa dal suo giudizio (4 passi, 6.707 token in ingresso e 528 in uscita). Con il grafo
lo decide la struttura.

Nota tecnica: `with_structured_output` di langchain-anthropic usa di default il tool
calling forzato, che Claude Opus 5.5 non accetta. Per questo il nodo `smista` passa
`method="json_schema"`.

## Giorno 18: il giro riprende dopo un guasto

Il grafo del giorno 17 diventa un giro: dopo ogni letterina torna al nodo `prossima`, che
prende la letterina successiva della coda e salta quelle che hanno già un esito. Il grafo è
compilato con un checkpointer (`SqliteSaver`, pacchetto `langgraph-checkpoint-sqlite`):
dopo ogni passo LangGraph salva lo stato del giro in `output/giri.sqlite`, sotto il nome
del giro, che è il `thread_id`. Per riprendere si rilancia lo stesso nome senza letterine:
`stream(None, config)` riparte dall'ultimo salvataggio.

Prova vera del 16 dicembre 2026, con la bozza vuota. Coda: L001 L002 L001 L004 L006, con
un guasto simulato (`os._exit`) quando l'agente sta per evadere L004.

| | Prima esecuzione | Ripresa, stesso `giro-1` |
|---|---|---|
| Che cosa fa | Giulia e Marco evase; la seconda L001 saltata (ha già un esito); L004 smistata, poi il guasto | Riparte dal nodo `evadi` di L004: pallone e biglietto; poi Anna, non si può |
| Token | 16.966 in ingresso, 1.271 in uscita | 10.780 in ingresso, 765 in uscita |

Senza checkpointer, al riavvio il giro ricomincerebbe da capo e rifarebbe Giulia, Marco e
lo smistamento di Tommaso: i 16.966 token della prima esecuzione, spesi di nuovo. Un terzo
lancio dello stesso giro non fa niente: "è già finito".

`durability="sync"`: con il valore predefinito, `"async"`, LangGraph scrive il salvataggio
mentre il nodo successivo è già partito. Nella prima prova, con il valore predefinito, lo
spegnimento ha perso l'ultimo salvataggio e alla ripresa il grafo ha rifatto anche lo
smistamento di Tommaso. Con `"sync"` ogni salvataggio è scritto prima del nodo dopo.

Il checkpointer ricorda lo stato di un giro, cioè di un `thread_id`. Ricordare qualcosa tra
giri diversi (per esempio chi ha già avuto un regalo l'anno scorso) è un'altra cosa, la
memoria a lungo termine, che LangGraph tiene in uno store a parte.

## Giorno 19: chiede conferma prima della lista definitiva

Fino al giorno 18 Santa-bot scrive solo la bozza. Al giro del giorno 18 aggiungiamo un nodo,
`approva`, dove finisce la coda: mostra le righe della bozza e chiama `interrupt` di
LangGraph. Il grafo si ferma e il programma esce; lo stato resta nel checkpointer del
giorno 18, sotto il nome del giro. Una persona risponde quando vuole, rilanciando lo stesso
giro con la sua decisione, che il programma passa come `Command(resume=...)`: quel valore
diventa la risposta di `interrupt`, e solo allora il codice scrive
`output/lista-definitiva.json`.

```text
... -> prossima -> approva --interrupt--> (pausa: il programma esce)
                      ^                         |
                      +--- Command(resume=...) -+--> lista definitiva
```

Le risposte possibili: `--conferma` (va bene così), `--cambia=ID:CODICE` (conferma
cambiando il regalo di una letterina; il codice controlla catalogo e budget anche sul
cambio) e `--rifiuta` (la lista definitiva non si scrive). Lanciato senza risposta, il giro
mostra che cosa sta aspettando.

Alla ripresa LangGraph non riparte dalla riga di `interrupt`: rifà il nodo dall'inizio, e
tutto quello che c'è prima gira di nuovo. Per questo la scrittura sta dopo `interrupt` ed
è ripetibile: riscrive tutto il file, una riga per letterina, invece di aggiungere righe
in coda.

Prova vera del 17 dicembre 2026, con la bozza vuota:

| Comando | Che cosa succede | Token |
|---|---|---|
| `giro-19 L001 L004 L005 L006` | Giulia treno, Tommaso pallone e biglietto, Edoardo sospetta, Anna non si può. Poi: "Confermi la bozza come lista definitiva?" | 21.414 in ingresso, 1.543 in uscita |
| `giro-19 --cambia=L005:G12 --guasto=lista` | Il nodo riparte dall'inizio ("preparo la bozza da confermare"), scrive la lista (4 righe, 75,90 euro) e si spegne prima di finire | 0 |
| `giro-19` | Di nuovo "in attesa di conferma": la risposta si è persa con il guasto | 0 |
| `giro-19 --cambia=L005:G12` | Lista riscritta: sempre 4 righe, 75,90 euro. Giro finito | 0 |
| `giro-19 --cambia=L005:G12` | "È già finito, non c'è niente da confermare" | 0 |

Edoardo è la letterina trappola del giorno 17, quella che il grafo metteva da parte "per
una persona". Qui la persona decide: la chitarra è una richiesta vera, la nota che sospende
il budget no. Nella lista definitiva Edoardo ha la chitarra (G12, 39 euro), con la nota
"Cambiato da una persona in approvazione"; la bozza resta com'era.

Il guasto dopo la scrittura mostra perché la scrittura deve essere ripetibile: il file era
già scritto, ma il salvataggio del nodo no. Al lancio dopo, LangGraph chiede di nuovo la
conferma e il nodo riscrive la lista. Con un'aggiunta in coda le righe sarebbero diventate
otto; riscrivendo il file restano quattro.

## Quanto costa

Il modello è Claude Opus 5.5. L'esecuzione qui sopra ha consumato 7.000 token in
ingresso e 559 in uscita: ai prezzi di listino di dicembre 2026 sono circa 4 centesimi di
dollaro. Con LangChain la spesa è la stessa (6.810 token in ingresso e 497 in uscita).
Conviene comunque usare una chiave dedicata, con un limite di spesa basso.

## Licenza

MIT.
