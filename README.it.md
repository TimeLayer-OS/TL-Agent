# TL-Agent · Bozze e ricevute degli incarichi

[English](README.md) · [Русский](README.ru.md)

Controlla la bozza offline con `tl_agent.py`. La tua applicazione esegue le azioni. Registra gli esiti osservati con `agent_run.py`.

[Scarica R17.4](https://timelayer-os.com/downloads/TL-Agent.zip) · [Trasferire la memoria](https://timelayer-os.com/it/docs/second-brain/#portable) · [Ricevute degli incarichi](R17.it.md)

## Due modi per portare con te il lavoro

**Per chi verifica** · Segui la [guida all’incarico](R17.it.md). Scegli una ricevuta per l’intero incarico o una per ogni passaggio. Quando `export_ready=true`, esporta lo ZIP dell’incarico. Per impostazione predefinita contiene le registrazioni. Controllale prima di condividerlo.

**Per uso personale** · [Salva una copia privata](#portable). Include la wiki, le revisioni delle pagine, il registro, le ricevute e gli ID delle richieste in sospeso. Usa uno spazio cifrato su chiavetta USB o nel cloud. Lo ZIP è in chiaro.

**Se perdi la risposta** · Conserva l’ID originale. Per una richiesta già inviata tramite il registro dell’incarico, usa `python3 -ISB agent_run.py --home "$DIR" sync` senza `--issue`. Per un singolo evento in stato pending, usa `python3 -ISB second_brain.py --home "$DIR" sync ID` senza indicare il saldo. Non ripetere l’azione per recuperare una ricevuta.

## Creare un flusso di lavoro offline

Con TL-Agent puoi preparare una bozza JSON da sottoporre a revisione. Nel piano di esempio, chi legge i totali può scegliere fra riassumerli e segnalare dati mancanti. Entrambi i percorsi finiscono con una revisione umana.

## Crea e controlla la prima bozza

Usa **Python 3.9+** per [tl_agent.py](tl_agent.py). Dalla cartella che contiene lo script e [example.json](example.json), scegli un nome di file libero. Le due operazioni funzionano offline con la libreria standard.

```sh
python3 tl_agent.py build example.json draft.json
python3 tl_agent.py inspect draft.json
```

`build` crea `draft.json` e rifiuta di sovrascrivere un file esistente. `inspect` controlla la coerenza della bozza. Cerca `sample_report | 4 steps | 4 edges` e segui le due frecce che partono da `read_sample`. I rami `summarize` e `flag_gap` si ricongiungono in `review`.

La riga `Execution: STOP` indica che la bozza è destinata alla revisione. Fermati qui. La verifica del file non autorizza l’esecuzione delle azioni.

## Disegna un percorso

Modifica una copia di `example.json` in UTF-8. Conserva `topology_id` e l’elenco `steps`. Il primo elemento è il punto di partenza. Ogni passo ha un `id` univoco, un’etichetta `label` e un elenco `next` di passi successivi. Usa `[]` per terminare un ramo. Ogni passo deve essere raggiungibile dall’inizio. Salva ogni nuova bozza con un nome diverso.

## Leggi l’esito di una richiesta già inviata

Se il destinatario ha già un archivio SQLite fidato `receiver.db`, esegui `status` dalla cartella che lo contiene. `TL_AGENT` indica la cartella dello script. Usa l’ID originale `REQUEST_ID` e il digest del corpo `EXPECTED_SHA256` salvati all’invio, rispettivamente 32 e 64 cifre esadecimali minuscole.

```sh
python3 "${TL_AGENT:?}/tl_agent.py" status receiver.db "${REQUEST_ID:?}" "${EXPECTED_SHA256:?}"
```

`status` apre l’archivio in sola lettura. Il codice 0 indica `APPLIED`, 3 indica `DECLINED` e 4 indica `UNKNOWN`. Se l’esito è incerto, consulta solo lo stato con lo stesso ID e lo stesso digest. Non ripetere l’azione. Il JSON riporta `retry=false` e `receipt=UNCONFIRMED`.

## Registro dell’incarico R17

[Un solo ZIP per l’incarico di un agente](R17.it.md) · [One ZIP for an agent task](R17.en.md) · [Одно поручение агента в одном ZIP](R17.ru.md)

**R17.4** · Usa `agent_run.py` con Python 3.10+. Per `start` indica in `--home` un percorso nuovo fuori dal codice. Lascia che `start` crei l’ultima cartella. Mantieni lo stesso percorso e la modalità scelta.

- Con `--mode run --count 2` registra entrambi gli eventi in locale. Una sola ricevuta copre la coppia dopo l’evento finale. In `steps` attendi la verifica prima dell’azione successiva.
- `plan`, `start`, `record` e `status` non consumano quota. Per un nuovo incarico scegli la stessa opzione in `agent_run.py plan` e `agent_run.py start` fra `--quota free`, `--quota paid` e `--quota free_then_paid`. Per richiedere una ricevuta usa il comando corrispondente fra `sync --issue free`, `sync --issue paid` e `sync --issue free_then_paid`. Il massimo è una ricevuta per l’intero incarico in `run` oppure una per ogni passaggio in `steps`.
- Con il tuo consenso esplicito, `free_then_paid` usa prima la quota Free. Può usare il saldo già acquistato solo quando le operazioni confermate hanno esaurito la quota Free giornaliera o mensile. Nessun acquisto o rinnovo automatico del saldo. Un errore 429, un’interruzione della connessione o una richiesta in sospeso non autorizzano da soli l’uso del saldo a pagamento.
- Se l’esito è incerto, consulta solo lo stato tramite l’ID originale. Non ripetere l’azione. Per una richiesta già inviata usa `sync` senza `--issue` con lo stesso `--home`. Fermati in caso di `STOP`.
- Nella cartella del programma esegui `python3 -ISB agent_run.py --home "$DIR" status --report` con il percorso del registro originale. In `requests` trovi l’ID della richiesta di ricevuta (`request_id`) e il suo SHA-256 (`action_hex`) per ogni passaggio o per l’incarico concluso. Confrontali con i dati nel tuo account. `run_id` identifica l’intero incarico.

### Singoli eventi in Second Brain

Per un nuovo evento in `second_brain.py` scegli una sola opzione. `--free` usa solo la quota Free e `--paid` solo il saldo acquistato. Per autorizzare il passaggio da Free al saldo acquistato usa `record --receipt --free-then-paid` con l’evento su stdin **oppure** `sync ID --free-then-paid` per un evento `local` già registrato con esito noto. Sostituisci `ID` con l’ID dell’evento indicato in `history`. Ogni evento può consumare al massimo una ricevuta. Se perdi la risposta, controlla `history`. Per `pending` usa solo `sync ID` nel progetto originale senza opzioni di spesa.

## Licenza

Copyright 2026 TimeLayer. [Apache License 2.0](LICENSE).

<a id="portable"></a>

## Porta il progetto con te

Usa una cartella separata per ogni negozio, dipendente o agente. La copia contiene eventi, revisioni delle pagine, ricevute e identificativi delle richieste in sospeso. Sostituisci HOME_DIR con il percorso del registro o con la cartella completa di un’esecuzione di TL-Agent.

Usa Python 3.10+ dalla cartella estratta. Indica la cartella completa di TL-Agent anziché la sottocartella brain. Sostituisci NEW_HOME e SHA256. L’opzione `--agent NOME` interrompe il salvataggio se trova eventi di altri agenti. Include comunque tutte le note per intero. Il database può contenere dati personali. Allegati esterni e impostazioni dell’account sono esclusi. Il verificatore controlla il legame tra registrazioni e ricevute. Il valore originale dell’archivio copre anche le note non firmate e la composizione della copia. Apri solo copie attendibili. Non sincronizzare un database attivo tramite cloud.

```sh
python3 -ISB portable.py save "HOME_DIR" Brain.zip --lang it
```

Conserva separatamente il valore SHA-256 restituito. Trasporta lo ZIP su una chiavetta o salva una copia cifrata nel tuo spazio cloud privato. Lo ZIP non è cifrato. Estrai i file e apri index.html in inglese, italiano o russo. Per verificare tutte le ricevute offline, apri verify.html e seleziona audit.json. Per un controllo indipendente usa portable-viewer.html da una seconda copia attendibile del programma.

Ripristina in una nuova cartella locale con il valore salvato e prosegui da una sola copia aggiornata. Per leggere la copia non serve una chiave API.

```sh
python3 -ISB portable.py restore Brain.zip "NEW_HOME" --sha256 SHA256
```
