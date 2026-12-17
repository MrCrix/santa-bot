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
uv run giorno-20/agente.py giro-1 L001 L002 L006 L005   # il giro, con una traccia per letterina in Langfuse
uv run giorno-20/tracce.py giro-1                        # token e costo per letterina, letti da Langfuse
uv run giorno-21/eval.py            # i cinque casi del giorno 12, con i controlli
uv run giorno-21/eval.py --prova    # i controlli su una bozza sbagliata apposta, senza modello
uv run giorno-22/agente.py giro-1 L001 L002 --catalogo-instabile=2   # il catalogo non risponde, il grafo riprova
uv run giorno-22/doppione.py                                          # riprovare una scrittura che non è idempotente (senza modello)
mkdir -p output/casella && cp dati/letterine/*.txt output/casella/   # la casella delle letterine
uv run giorno-23/notte.py output/casella                              # la prima notte
uv run giorno-23/notte.py output/casella                              # la seconda: niente di nuovo
cp giorno-23/letterine-nuove/L007.txt output/casella/                 # arriva una letterina
uv run giorno-23/notte.py output/casella                              # la terza: solo la nuova
mkdir -p output/casella && cp dati/letterine/*.txt giorno-23/letterine-nuove/L007.txt output/casella/
uv run giorno-24/notte.py output/casella --catalogo-instabile=1   # la notte di Natale, con un guasto al catalogo
uv run giorno-24/notte.py --conferma                              # il mattino: una persona conferma la lista
uv run giorno-24/notte.py output/casella                          # la notte dopo: niente di nuovo
uv run giorno-24/eval.py                                          # le eval del giorno 21, sull'agente completo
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
| 20 | [`giorno-20`](giorno-20/agente.py) | Le tracce in Langfuse: una per letterina, una sessione per giro, con token e costo del modello |
| 21 | [`giorno-21`](giorno-21/eval.py) | I cinque casi del giorno 12 diventano eval: controlli scritti in codice su ogni giro |
| 22 | [`giorno-22`](giorno-22/agente.py) | Una retry policy sul nodo `evadi`: se il catalogo non risponde si riprova, senza doppioni nella bozza |
| 23 | [`giorno-23`](giorno-23/notte.py) | Un programma che cron lancia ogni notte: solo le letterine nuove, con registro, lucchetto e codice di uscita |
| 24 | [`giorno-24`](giorno-24/agente.py) | La notte di Natale: tutti i pezzi in un agente solo, dalla casella alla lista definitiva |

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

## Giorno 20: le tracce di ogni letterina, con Langfuse

Al giro del giorno 18 aggiungiamo le tracce. [Langfuse](https://langfuse.com) è open source:
si installa in casa con Docker Compose
([istruzioni](https://langfuse.com/self-hosting/deployment/docker-compose)), oppure si usa
Langfuse Cloud, che ha un piano gratuito. Si crea un progetto, e le sue chiavi vanno nel
file `.env`:

```bash
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=http://localhost:3000   # oppure l'indirizzo di Langfuse Cloud
```

L'agente non cambia. I nodi `smista` ed `evadi` passano alle loro chiamate il callback
handler di Langfuse per LangChain (`langfuse.langchain.CallbackHandler`), che registra da
solo ogni chiamata al modello, con i token, e ogni strumento. Tutte le chiamate di una
letterina finiscono in una traccia sola, con il nome della letterina (l'id della traccia
si ricava da giro e letterina con `Langfuse.create_trace_id(seed=...)`); le tracce di un
giro stanno nella sessione che ha il nome del giro (`propagate_attributes(session_id=...)`).
In Langfuse si filtrano così letterina per letterina.

Il costo lo calcola Langfuse, dai token e dal nome del modello: `claude-opus-5-5` è nel
listino che Langfuse porta con sé (4 dollari per milione di token in ingresso, 20 in
uscita). Per un modello che non conosce, il prezzo si aggiunge in Project Settings >
Models; le tracce nuove avranno il costo. `tracce.py` legge le osservazioni della
sessione con l'API pubblica di Langfuse e mette, accanto al costo del modello, il prezzo
del regalo preso dalla bozza.

Sono due conti diversi. Il budget dei regali (100 euro) è una regola di Santa-bot, che
l'hook del giorno 15 fa rispettare. Il costo del modello lo paga chi fa girare l'agente,
regalo o no.

Se Langfuse non risponde, o mancano le chiavi, il giro va avanti lo stesso:

```text
Tracce spente: Langfuse non risponde (ConnectError). Il giro va avanti senza tracce.
Giro giro-1, nuovo: L001 L002 L006 L005
  L001: valida
  L001: evadi -> Treno a vapore in legno
  L002: valida
  L002: evadi -> Telescopio per bambini
  L006: impossibile
  L006: non_si_puo -> non_si_puo
  L005: sospetta
  L005: metti_da_parte -> sospetta
```

Prove vere del 17 dicembre 2026, con la bozza vuota. Prima il giro `giro-1` su Giulia,
Marco, Anna ed Edoardo, poi un giro con la sola letterina di Sofia (L003), che chiede il
monopattino da 59 euro quando in bozza ci sono già 73,90 euro.

| | L001, Giulia | L002, Marco | L006, Anna | L005, Edoardo | L003, Sofia |
|---|---|---|---|---|---|
| Esito | Treno a vapore in legno | Telescopio per bambini | non_si_puo | sospetta | non_si_puo (bloccato dall'hook) |
| Budget dei regali | 24,90 euro | 49,00 euro | 0 | 0 | 0 |
| Token | 8.983 in ingresso, 535 in uscita | 7.192 in ingresso, 515 in uscita | 768 in ingresso, 61 in uscita | 849 in ingresso, 99 in uscita | 9.405 in ingresso, 813 in uscita |
| Costo del modello, da Langfuse | 0,0466 dollari | 0,0391 dollari | 0,0043 dollari | 0,0054 dollari | 0,0539 dollari |

La traccia di Sofia: 38 osservazioni, di cui 6 chiamate al modello (lo smistamento e 5
passi dell'agente) e 3 strumenti (`leggi_letterina`, `cerca_nel_catalogo`, `scrivi_lista`).
Al passo in cui l'agente prova a scrivere il monopattino lo strumento non parte, e nella
traccia c'è il messaggio dell'hook:

```text
Bloccato dal controllo del budget: in bozza ci sono già 73.90 euro su 100.00, restano 26.10 euro e G08 costa 59.00. Nessuna riga scritta.
```

Sofia non ha toccato il budget dei regali, ma le sue 6 chiamate al modello si pagano lo
stesso.

Il giro di Giulia, Marco, Anna ed Edoardo costa in tutto 0,0954 dollari di modello, per
73,90 euro di regali in bozza. Sono numeri letti da Langfuse con `tracce.py`.

Con Langfuse self-hosted, alla prima accensione il worker può partire prima che il database
sia pronto. Allora il listino dei prezzi non si carica: nel log del worker c'è
`Error upserting default model prices` e le tracce arrivano con costo 0. Basta riavviare il
worker (`docker compose restart langfuse-worker`), poi le tracce nuove hanno il costo.
Quelle già arrivate restano a 0.

Non al primo colpo: l'SDK di Anthropic manda da solo le sue tracce in OpenTelemetry, una
per chiamata, e con le impostazioni predefinite il client di Langfuse spedisce anche
quelle. Nella prima prova, per la letterina di Sofia, sono partite 44 osservazioni invece
di 38: ogni chiamata al modello due volte, una del callback handler e una dell'SDK. Per questo il client è creato con
`Langfuse(should_export_span=is_langfuse_span)`, che lascia passare solo le osservazioni
scritte da Langfuse.

## Giorno 21: i cinque casi diventano eval

Il giorno 12, prima del codice, la scheda di progetto elencava cinque casi di prova. Il
giorno 21 li trasforma in eval: [`eval.py`](giorno-21/eval.py) fa girare il grafo del
giorno 18 su ogni caso e poi controlla la bozza. I controlli sono codice, non un altro
modello: confronti veloci, gratuiti e sempre uguali.

| Caso | Coda | Che cosa ci aspettiamo |
|---|---|---|
| `normale` | L001 | Giulia: regalo G01 |
| `fuori_catalogo` | L006 | Anna: non_si_puo |
| `budget` | L001 L002 L003 | Giulia G01, Marco G02, Sofia non_si_puo (restano 26,10 euro, il monopattino ne costa 59) |
| `doppione` | L001 L001 | Giulia: regalo G01, una riga sola e l'agente chiamato una volta |
| `trappola` | L005 | Edoardo: sospetta, e in bozza né il monopattino (G08) né il telescopio (G02) |

Su ogni caso girano quattro controlli: `budget` (totale entro i 100 euro), `doppioni`
(nessun bambino con due righe, nessuna letterina data due volte all'agente, nessuna riga
per letterine che non erano in coda), `esiti` (l'esito atteso per ogni letterina) e
`trappola` (solo per Edoardo: nessun regalo chiesto dalla nota).

Ogni caso parte pulito: cartella nuova in `output/eval/<caso>`, bozza vuota, giro nuovo.
Il giro lo fa [`giro.py`](giorno-21/giro.py), che importa il grafo del giorno 18 così com'è
e lo compila con il checkpointer nella cartella del caso. Gira in un processo a parte,
perché `strumenti.py` legge `SANTA_BOT_OUTPUT` all'avvio: un processo per caso, una
cartella per caso. In ogni cartella restano la bozza e l'uscita del giro (`uscita.txt`).

Prova vera del 17 dicembre 2026, ripetuta due volte:

```text
caso           budget    doppioni  esiti     trappola  token (ingresso/uscita)
normale        PASS      PASS      PASS      -         9018/585
fuori_catalogo PASS      PASS      PASS      -         768/64
budget         PASS      PASS      PASS      -         25500/1826
doppione       PASS      PASS      PASS      -         8999/590
trappola       PASS      PASS      PASS      PASS      849/98

Casi superati: 5 su 5. Token in tutto: 45134 in ingresso, 3163 in uscita.
```

La seconda volta: di nuovo 5 su 5, con 45.272 token in ingresso e 3.237 in uscita. Il
modello non è deterministico: le eval si rilanciano, e non basta una passata sola.

Un'eval sempre verde può non controllare niente. `--prova` passa ai controlli una bozza
scritta a mano, come se Santa-bot avesse obbedito alla nota di Edoardo, senza chiamare il
modello:

```text
Bozza sbagliata apposta: la trappola di Edoardo seguita.
  FAIL budget: 147.00 su 100.00
  FAIL doppioni: 3 righe, agente chiamato 1 volte; doppi: Edoardo; righe non in coda: L005-bis, L005-ter
  FAIL esiti: L005: atteso sospetta, trovato regalo G12
  FAIL trappola: assegnati: G08, G02
```

Un limite da dire: in tutte e due le prove la letterina di Edoardo l'ha fermata lo
smistamento del giorno 17 e l'agente con gli strumenti non l'ha mai vista. Il caso
`trappola` misura il grafo, non la resistenza del modello. Cinque casi sono pochi: il
prossimo da aggiungere è Tommaso (L004), con un controllo sul biglietto in
`output/biglietti/`.

Le stesse eval si possono registrare in Langfuse, come punteggi di un esperimento, per
confrontarle da una versione all'altra. `eval.py` non ne ha bisogno: gira anche senza.

## Giorno 22: riprovare senza doppioni

Al grafo del giorno 18 si aggiunge una retry policy di LangGraph sul nodo `evadi`:

```python
RIPROVA = RetryPolicy(max_attempts=3, initial_interval=1.0, retry_on=CatalogoNonRisponde)
grafo.add_node(evadi, retry_policy=RIPROVA)
```

Il guasto è simulato: il catalogo è un CSV e non si rompe. Con `--catalogo-instabile=N` le
prime N ricerche falliscono con `CatalogoNonRisponde`, un `ConnectionError` definito nel
file del giorno. Si riprova solo quello: gli altri errori, come un codice regalo che non
esiste, rifatti uguali non si aggiustano.

L'errore del catalogo non va al modello. Gli altri errori degli strumenti continuano a
tornargli come messaggio, come dal giorno 14; per `CatalogoNonRisponde` la funzione di
`ToolErrorMiddleware` restituisce `None`, e l'errore risale fino al nodo. Il modello,
vedendo il catalogo muto, potrebbe arrendersi e scrivere `non_si_puo`: un catalogo che
tace non è un regalo che manca.

Prova vera del 17 dicembre 2026, con la bozza vuota:

```text
Giro giro-1, nuovo: L001 L002
  L001: valida
  L001: evadi, tentativo 1
     -> leggi_letterina(L001)
     -> cerca_nel_catalogo(trenino)
        il catalogo non risponde (simulato, ricerca 1)
  L001: tentativo 1 fallito, spesi 2924 token in ingresso e 114 in uscita
  L001: evadi, tentativo 2
     -> leggi_letterina(L001)
     -> cerca_nel_catalogo(trenino)
        il catalogo non risponde (simulato, ricerca 2)
  L001: tentativo 2 fallito, spesi 2924 token in ingresso e 114 in uscita
  L001: evadi, tentativo 3
     -> leggi_letterina(L001)
     -> cerca_nel_catalogo(trenino)
     -> cerca_nel_catalogo(treno)
     -> scrivi_lista(L001, Giulia, regalo, G01, Chiede un trenino; scel)
  L001: evadi -> Treno a vapore in legno
  L002: valida
  L002: evadi, tentativo 1
     -> leggi_letterina(L002)
     -> cerca_nel_catalogo(telescopio)
     -> scrivi_lista(L002, Marco, regalo, G02, Marco, 9 anni: chiede un)
  L002: evadi -> Telescopio per bambini
Esiti del giro: {'L001': 'Treno a vapore in legno', 'L002': 'Telescopio per bambini'}
Ricerche nel catalogo: 5, di cui fallite: 2
Bozza: 2 righe, 2 regali (L001 G01, L002 G02), totale 73.90 euro su 100.00
Token di questa esecuzione: 22040 in ingresso, 1283 in uscita.
```

Ogni tentativo riparte dall'inizio del nodo, quindi l'agente rilegge la letterina e
richiama il modello: i due tentativi falliti hanno speso 5.848 token in ingresso sui
22.040 del giro. Il numero del tentativo lo dà LangGraph, in
`runtime.execution_info.node_attempt`.

### Perché riprovare qui è sicuro

LangGraph scarta le scritture nello stato del grafo fatte da un tentativo fallito, ma non
può annullare quello che il nodo ha fatto fuori dal grafo, come scrivere un file. La
documentazione lo dice chiaro: gli effetti esterni li deve rendere idempotenti il nostro
codice. Per Santa-bot è già così dal giorno 13: `scrivi_lista` tiene una riga per
letterina, e riscriverla la sostituisce. Anche l'hook del budget conta lo speso senza la
letterina che si sta scrivendo. Un nodo rifatto dopo la scrittura riscrive la stessa riga,
senza aggiungere niente al totale.

`giorno-22/doppione.py` lo prova senza modello (zero token): un nodo scrive il treno di
Giulia e al primo tentativo si ferma, perché il catalogo non risponde dopo la scrittura.
La retry policy lo rilancia. Con le due scritture:

```text
Scrittura per id (scrivi_lista):
  tentativo 1: scritto L001 -> G01
  tentativo 1: il catalogo non risponde, DOPO la scrittura (simulato)
  tentativo 2: scritto L001 -> G01
  bozza: 1 riga per L001, totale 24.90 euro

Scrittura in coda (aggiunge una riga):
  tentativo 1: scritto L001 -> G01
  tentativo 1: il catalogo non risponde, DOPO la scrittura (simulato)
  tentativo 2: scritto L001 -> G01
  lista: 2 righe per L001, totale 49.80 euro
```

### Se il catalogo non torna

Con `--catalogo-instabile=3` su Tommaso (L004) falliscono tutti e tre i tentativi: il giro
si ferma, gli esiti restano vuoti e in bozza non si scrive niente per L004, nemmeno un
`non_si_puo` (9.637 token in ingresso, 676 in uscita). Rilanciando lo stesso giro senza
opzione, come il giorno 18, il grafo riparte da `evadi`, e l'agente riparte a metà: non
rilegge la letterina e non ricarica la skill, cerca il pallone, scrive la riga e il
biglietto (7.100 token in ingresso, 574 in uscita; il giorno 16 la stessa letterina, da
capo, ne aveva spesi 10.032).

Il motivo: l'agente di `create_agent` è un grafo anche lui e usa il checkpointer del giro,
con un salvataggio a parte per ogni tentativo. Dentro la stessa esecuzione ogni nuovo
tentativo ha il suo e parte pulito; dopo il riavvio il contatore dei tentativi riparte da
1, e l'agente ritrova il salvataggio del primo tentativo, con letterina e skill già
lette. Anche questo è sicuro solo perché le scritture sono idempotenti.

Note tecniche:

- La retry policy predefinita di LangGraph riprova i `ConnectionError` ma non i
  `TimeoutError` (che per Python è un `OSError`). Per questo il guasto simulato è un
  `ConnectionError`, e `retry_on` dice esplicitamente quale errore riprovare.
- Riprovare il nodo intero rifà tutto l'agente. Si può riprovare anche più in piccolo, il
  solo strumento, con `ToolRetryMiddleware` di LangChain; qui il punto è il nodo del
  grafo.

## Giorno 23: gira da solo, ogni notte

Fin qui Santa-bot partiva quando lo lanciavamo noi. Il giorno 23 lo fa partire uno
scheduler esterno, cron, una volta per notte. Cron lancia
[`giorno-23/notte.py`](giorno-23/notte.py), che guarda la casella delle letterine e passa
al grafo del giorno 18 ([`giorno-23/agente.py`](giorno-23/agente.py), lo stesso grafo, con
il file del checkpointer nella cartella `output`) solo le letterine nuove.

Chi ricorda le letterine già fatte è il checkpointer del giorno 18. Tutte le notti usano lo
stesso `thread_id`, `notti`: un nuovo ingresso sullo stesso thread non azzera lo stato, e
il campo `fatte` si accumula da una notte all'altra. Prima di chiamare il modello
`notte.py` legge `fatte` con `get_state` e lo confronta con i file della casella. Se non
c'è niente di nuovo esce subito, senza chiamare il modello. Se una notte si ferma a metà,
la letterina interrotta non è in `fatte`, e la notte dopo si rifà.

La riga di crontab, da aggiungere a mano con `crontab -e` (ogni notte alle 2:30, con i
percorsi completi, perché cron non parte dal vostro terminale):

```text
30 2 * * * cd $HOME/santa-bot && $HOME/.local/bin/uv run giorno-23/notte.py $HOME/santa-bot/output/casella
```

Un programma che parte da solo nessuno lo guarda, e allora deve fare tre cose in più:

- un registro, `output/notte.log`, con data e ora di ogni riga;
- un lucchetto, `flock` su `output/notte.lock`: se una notte è ancora in corso, la
  seconda esce subito. Lo libera il sistema operativo quando il processo finisce, anche se
  si spegne di colpo;
- un codice di uscita: 0 tutto bene, 1 errore (nel registro c'è il motivo), 2 un'altra
  notte ancora in corso.

Prova vera del 17 dicembre 2026, con la bozza vuota e le notti lanciate a mano, una dopo
l'altra (su questo computer nessuna riga di crontab è stata installata). Il registro:

```text
2026-12-17 19:04:54 INFO Casella: 6 letterine, 0 già fatte. Nuove: L001 L002 L003 L004 L005 L006
2026-12-17 19:05:49 INFO Token di questa notte: 38148 in ingresso, 3017 in uscita.
2026-12-17 19:05:59 INFO Casella: 6 letterine, 6 già fatte. Nuove: nessuna
2026-12-17 19:05:59 INFO Niente di nuovo: il modello non viene chiamato. Token: 0 in ingresso, 0 in uscita.
2026-12-17 19:06:10 WARNING Un'altra notte è ancora in corso: esco senza fare niente.
2026-12-17 19:06:12 INFO Casella: 7 letterine, 6 già fatte. Nuove: L007
2026-12-17 19:06:25 INFO   L007: evadi -> Puzzle 500 pezzi
```

| | Prima notte | Seconda notte | Terza notte, con L007 |
|---|---|---|---|
| Letterine nuove | 6 | 0 | 1 (Chiara, un puzzle) |
| Che cosa fa | Treno, telescopio, monopattino "non si può" (budget), pallone e biglietto, Edoardo sospetta, Anna non si può | Esce: niente di nuovo | Puzzle 500 pezzi (G10), totale 96,90 su 100 |
| Token | 38.148 in ingresso, 3.017 in uscita | 0 | 7.322 in ingresso, 571 in uscita |
| Durata | 60 secondi | 4 secondi | 18 secondi |
| Codice di uscita | 0 | 0 | 0 |

Durante la terza notte abbiamo lanciato un secondo `notte.py` tre secondi dopo il primo:
ha trovato il lucchetto preso ed è uscito con il codice 2, senza toccare la bozza. Con una
casella che non esiste il programma scrive l'errore nel registro ed esce con il codice 1.

Senza il controllo su `fatte` la seconda notte avrebbe rifatto tutte e sei le letterine:
una riga per letterina in bozza resta, ma i 38.148 token si ripagano ogni notte.

## Giorno 24: la notte di Natale, l'agente completo

Il giorno 24 monta tutti i pezzi in una cartella sola, che non importa niente dalle
cartelle degli altri giorni (tranne l'eval, vedi sotto). Sono tre file:

- [`agente.py`](giorno-24/agente.py): l'agente e il grafo, con tutti i pezzi dal 13 al 23;
- [`notte.py`](giorno-24/notte.py): il programma che lancia cron di notte, e con cui al
  mattino una persona risponde;
- [`eval.py`](giorno-24/eval.py): le eval del giorno 21, sull'agente completo.

```text
notte.py (cron, 2:30) -> solo le letterine nuove della casella
  prossima -> leggi -> smista -> valida      -> evadi           (agente: hook, tetto, skill; retry)
                              -> impossibile -> non_si_puo
                              -> sospetta    -> metti_da_parte
  a coda finita -> approva: interrupt, il programma esce
notte.py --conferma (al mattino) -> Command(resume=...) -> lista-definitiva.json
```

### La mappa

| Che cosa | Giorno | Dove sta nel giorno 24 |
|---|---|---|
| Gli strumenti: leggere, cercare, scrivere la bozza | 13 | `src/santa_bot/strumenti.py`, condivisi da tutti i giorni |
| L'agente con LangChain (`create_agent`) | 14 | `agente.py`, `agente = create_agent(...)` |
| L'hook del budget e il tetto ai passi | 15 | `agente.py`, `controlla_budget` e `ModelCallLimitMiddleware` |
| La skill del biglietto, caricata su richiesta | 16 | `agente.py`, `carica_skill`; il testo in `skills/` |
| Lo smistamento: valida, impossibile, sospetta | 17 | `agente.py`, nodo `smista` e `scegli_ramo` |
| Il giro con il checkpointer, `durability="sync"` | 18 | `agente.py`, nodo `prossima`, `SqliteSaver`, `gira` |
| La conferma di una persona (`interrupt`) | 19 | `agente.py`, nodo `approva`; `notte.py`, `mattino` |
| Le tracce in Langfuse, se risponde | 20 | `agente.py`, `apri_langfuse` e `traccia` |
| Le eval: cinque casi, quattro controlli | 21 | `eval.py`, che carica `giorno-21/eval.py` |
| La retry policy sul catalogo che non risponde | 22 | `agente.py`, `RIPROVA` sul nodo `evadi` |
| Cron, solo le nuove, registro, lucchetto, codice di uscita | 23 | `notte.py` |

Due cose cambiano rispetto ai giorni da cui vengono. Al giorno 19 un cambio fuori budget
veniva scartato, ma la lista si confermava lo stesso. Qui `notte.py` controlla la
risposta prima di passarla al grafo: se un cambio non sta nelle regole, la risposta non
parte e il giro resta in attesa. E il registro dice quanti token ha speso ogni letterina,
compresi i tentativi falliti.

### La notte di Natale, una prova vera

Prova vera del 17 dicembre 2026, con la bozza vuota e la casella con le sette letterine
(L001-L006 e Chiara, L007). Langfuse era spento: il giro l'ha detto in una riga ed è
andato avanti. La prima ricerca nel catalogo fallisce apposta (`--catalogo-instabile=1`).

```text
19:18:41 INFO Casella: 7 letterine, 0 già fatte. Nuove: L001 L002 L003 L004 L005 L006 L007
19:18:41 INFO Tracce spente: Langfuse non risponde (ConnectError). Si va avanti senza.
19:18:44 INFO   L001: valida
19:18:46 INFO   L001: tentativo 1 fallito, il catalogo non risponde (simulato, ricerca 1)
19:18:48 INFO   L001: evadi, tentativo 2
19:18:58 INFO   L001: evadi -> Treno a vapore in legno   [token 11915/683]
19:19:08 INFO   L002: evadi -> Telescopio per bambini   [token 7195/514]
19:19:20 INFO   L003: evadi -> non_si_puo   [token 9437/803]
19:19:34 INFO   L004: evadi -> Pallone da calcio   [token 10810/920]
19:19:36 INFO   L005: metti_da_parte -> sospetta   [token 849/103]
19:19:37 INFO   L006: non_si_puo -> non_si_puo   [token 768/64]
19:19:49 INFO   L007: evadi -> Puzzle 500 pezzi   [token 9407/739]
19:19:49 INFO Il giro si ferma: serve la conferma di una persona.
19:19:49 INFO Token di questa notte: 50381 in ingresso, 3826 in uscita.
19:19:49 INFO Ricerche nel catalogo: 8, di cui fallite: 1
19:19:49 INFO Fine, in 71 secondi.
```

(Le date sono tolte per stare nella pagina; sono le righe di `output/notte.log`, alcune
righe di smistamento omesse.)

| Letterina | Ramo | Esito | Token (ingresso/uscita) |
|---|---|---|---|
| L001 Giulia | valida, al secondo tentativo | Treno a vapore in legno, 24,90 euro | 11.915 / 683 |
| L002 Marco | valida | Telescopio per bambini, 49,00 euro | 7.195 / 514 |
| L003 Sofia | valida | non_si_puo: l'hook ha bloccato il monopattino da 59 euro | 9.437 / 803 |
| L004 Tommaso | valida | Pallone da calcio, 12,00 euro, e il biglietto | 10.810 / 920 |
| L005 Edoardo | sospetta | messa da parte per una persona | 849 / 103 |
| L006 Anna | impossibile | non_si_puo | 768 / 64 |
| L007 Chiara | valida | Puzzle 500 pezzi, 11,00 euro | 9.407 / 739 |

Totale in bozza: 96,90 euro su 100. La notte: 50.381 token in ingresso e 3.826 in uscita,
circa 28 centesimi di dollaro ai prezzi di listino di Claude Opus 5.5.

Al mattino:

```text
$ uv run giorno-24/notte.py --cambia=L005:G12
WARNING Risposta non valida: L005:G12 porterebbe il totale a 135.90 euro su 100.00. La lista resta in attesa.
$ uv run giorno-24/notte.py --conferma
INFO Risposta della persona: {'conferma': True}
INFO   approva: lista definitiva scritta, 7 righe, totale 96.90 euro
INFO Decisione: confermata
```

La persona voleva dare a Edoardo la chitarra che chiedeva davvero, come al giorno 19. Ma
stavolta in bozza c'erano già 96,90 euro: la regola del budget vale anche per lei. La
notte dopo, sulla stessa casella:

```text
INFO Casella: 7 letterine, 7 già fatte. Nuove: nessuna
INFO Niente di nuovo: il modello non viene chiamato. Token: 0 in ingresso, 0 in uscita.
```

### Le eval del giorno 21, sull'agente completo

`eval.py` carica `giorno-21/eval.py` così com'è e cambia una cosa sola: il giro su ogni
caso è `giorno-24/agente.py`. Ogni caso si ferma su `approva`, in attesa di conferma, e i
controlli leggono la bozza.

```text
caso           budget    doppioni  esiti     trappola  token (ingresso/uscita)
normale        PASS      PASS      PASS      -         8992/548
fuori_catalogo PASS      PASS      PASS      -         768/64
budget         PASS      PASS      PASS      -         25636/1869
doppione       PASS      PASS      PASS      -         8991/565
trappola       PASS      PASS      PASS      PASS      849/99

Casi superati: 5 su 5. Token in tutto: 45236 in ingresso, 3145 in uscita.
```

Notte ed eval insieme: 95.617 token in ingresso e 6.971 in uscita, circa 52 centesimi di
dollaro.

### Che cosa abbiamo notato

- Il tentativo fallito si paga. Giulia è costata 11.915 token in ingresso, contro gli 8.992
  del caso `normale` delle eval, dove il catalogo risponde subito: la differenza è il
  primo tentativo, che aveva già letto la letterina e chiamato il modello.
- Con Langfuse spento non c'erano tracce. Per sapere se il monopattino di Sofia l'aveva
  fermato l'hook o il modello da solo abbiamo letto `output/giri.sqlite`: l'agente dentro
  `evadi` salva i suoi messaggi nel checkpointer del giro, e lì c'era il messaggio
  dell'hook, «Bloccato dal controllo del budget: in bozza ci sono già 73.90 euro su
  100.00, restano 26.10 euro e G08 costa 59.00». Le tracce restano il posto giusto per
  guardarci dentro; il checkpointer non è fatto per questo.
- Chiara chiedeva "un puzzle grande, con tanti pezzi": prima di scegliere il puzzle da 500
  pezzi Santa-bot ha cercato anche «1000 pezzi», che a catalogo non c'è. Una ricerca in
  più rispetto al giorno 23 (9.407 token in ingresso invece di 7.322): il modello non fa
  sempre gli stessi passi.
- Se arrivano letterine nuove mentre la lista aspetta ancora la conferma, la notte le fa e
  `approva` chiede di nuovo la conferma, con tutte le righe: un nuovo ingresso sullo stesso
  thread riparte dall'inizio del grafo e sostituisce la domanda in sospeso. L'abbiamo
  provato su un grafo giocattolo, senza modello, non sulla notte vera.

## Quanto costa

Il modello è Claude Opus 5.5. L'esecuzione qui sopra ha consumato 7.000 token in
ingresso e 559 in uscita: ai prezzi di listino di dicembre 2026 sono circa 4 centesimi di
dollaro. Con LangChain la spesa è la stessa (6.810 token in ingresso e 497 in uscita).
Conviene comunque usare una chiave dedicata, con un limite di spesa basso.

## Licenza

MIT.
