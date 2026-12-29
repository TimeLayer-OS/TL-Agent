# TL-Agent · Bozze e ricevute degli incarichi

[English](README.md) · [Русский](README.ru.md)

Controlla la bozza offline con `tl_agent.py`. La tua applicazione esegue le azioni. Registra gli esiti osservati con `agent_run.py`.

[Scarica R17.7](https://timelayer-os.com/downloads/TL-Agent.zip) · [Trasferire la memoria](https://timelayer-os.com/it/docs/second-brain/#portable) · [Ricevute degli incarichi](R17.it.md)

## Due modi per portare con te il lavoro

**Per chi verifica** · Segui la [guida all’incarico](R17.it.md). Scegli una ricevuta per l’intero incarico o una per ogni passaggio. Quando `export_ready=true`, esegui `export`. Lo ZIP dell’incarico è in chiaro e include le registrazioni per impostazione predefinita. Controlla il contenuto e condividilo solo con chi è incaricato della verifica.

**Per uso personale** · [Salva una copia cifrata](#portable). Trasferisci l’intero progetto nel file `Brain.tlbrain`. Conserva separatamente la frase segreta e il valore SHA-256 originale. La ricevuta non consente di aprire l’archivio.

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

**R17.7** · Usa `agent_run.py` con Python 3.10+. Per `start` indica in `--home` un percorso nuovo fuori dal codice. Lascia che `start` crei l’ultima cartella. Mantieni lo stesso percorso e la modalità scelta.

- Con `--mode run --count 2` registra entrambi gli eventi in locale. Una sola ricevuta copre la coppia dopo l’evento finale. In `steps` attendi la verifica prima dell’azione successiva.
- `plan`, `start`, `record` e `status` non consumano quota. Per un nuovo incarico scegli la stessa opzione in `agent_run.py plan` e `agent_run.py start` fra `--quota free`, `--quota paid` e `--quota free_then_paid`. Per richiedere una ricevuta usa il comando corrispondente fra `sync --issue free`, `sync --issue paid` e `sync --issue free_then_paid`. Il massimo è una ricevuta per l’intero incarico in `run` oppure una per ogni passaggio in `steps`.
- Con il tuo consenso esplicito, `free_then_paid` usa prima la quota Free. Può usare il saldo già acquistato solo quando le operazioni confermate hanno esaurito la quota Free giornaliera o mensile. Nessun acquisto o rinnovo automatico del saldo. Un errore 429, un’interruzione della connessione o una richiesta in sospeso non autorizzano da soli l’uso del saldo a pagamento.
- Se l’esito è incerto, consulta solo lo stato tramite l’ID originale. Non ripetere l’azione. Per una richiesta già inviata usa `sync` senza `--issue` con lo stesso `--home`. Fermati in caso di `STOP`.
- In `status --report` e nel lettore portatile, `pending` indica quante ricevute mancano. `without_reservation` conta le richieste non ancora inviate. Per `lookup_only`, esegui `sync` senza `--issue` per controllare la richiesta esistente.
- Esporta quando `export_ready` è true. Usa `repair-local` solo per le voci elencate in `repair_local`. Ripristina una copia precedente in una nuova cartella per aggiornare il lettore. L’archivio originale resta invariato.
- Se perdi la risposta alla prima richiesta di ricevuta, esegui `sync` senza `--issue` nella stessa cartella `--home`. Il comando verifica l’ID della richiesta originale senza emettere una seconda ricevuta, anche se ci sono passaggi ancora da inviare. Dopo la conferma del primo risultato, puoi inviare questi passaggi solo eseguendo esplicitamente `sync --issue` con la quota iniziale.
- Nelle copie salvate e ripristinate, il riepilogo di sistema segue la lingua della pagina. Le tue annotazioni restano nella lingua originale.
- Nella cartella del programma esegui `python3 -ISB agent_run.py --home "$DIR" status --report` con il percorso del registro originale. In `requests` trovi l’ID della richiesta di ricevuta (`request_id`) e il suo SHA-256 (`action_hex`) per ogni passaggio o per l’incarico concluso. Confrontali con i dati nel tuo account. `run_id` identifica l’intero incarico.

### Singoli eventi in Second Brain

Per un nuovo evento in `second_brain.py` scegli una sola opzione. `--free` usa solo la quota Free e `--paid` solo il saldo acquistato. Per autorizzare il passaggio da Free al saldo acquistato usa `record --receipt --free-then-paid` con l’evento su stdin **oppure** `sync ID --free-then-paid` per un evento `local` già registrato con esito noto. Sostituisci `ID` con l’ID dell’evento indicato in `history`. Ogni evento può consumare al massimo una ricevuta. Se perdi la risposta, controlla `history`. Per `pending` usa solo `sync ID` nel progetto originale senza opzioni di spesa.

## Licenza

Copyright 2026 TimeLayer. [Apache License 2.0](LICENSE).

<a id="portable"></a>

## Trasferisci il progetto in un archivio cifrato

Usa una cartella separata per ogni negozio, dipendente o agente. La copia contiene l’intero database del progetto, inclusi il testo di tutte le note, le revisioni delle pagine, il registro, le ricevute e gli ID delle richieste in sospeso. Gli allegati esterni e le impostazioni dell’account restano sul dispositivo originale.

L’opzione `--agent NOME` interrompe l’esportazione se il registro contiene eventi di un altro agente. Tutte le note restano incluse per intero. La modalità aziendale non è ancora disponibile.

### Prepara entrambi i dispositivi

Installa Python 3.10+ e il client su entrambi i dispositivi. Prima di disconnetterti, installa la libreria con supporto per Argon2id e AES-256-GCM nell’ambiente virtuale Python attivo.

```sh
python3 -m pip install 'cryptography>=44'
```

Esegui i comandi seguenti dalla cartella estratta del client con lo stesso ambiente attivo. Il salvataggio, il ripristino e la verifica delle ricevute esistenti funzionano offline, senza chiave API e senza emettere nuove ricevute.

### Salva una copia privata

Sospendi le scritture nel progetto. Sostituisci `HOME_DIR` con il percorso del registro. Per TL-Agent seleziona l’intera cartella dell’incarico, inclusa la sottocartella `brain`. Salva il nuovo file fuori da questa cartella. Il formato `.tlbrain` usa la cifratura per impostazione predefinita.

```sh
python3 -IB portable.py save "HOME_DIR" Brain.tlbrain --lang it
```

Nel terminale inserisci due volte una frase segreta dedicata di almeno 16 caratteri. I caratteri restano nascosti. Custodisci la frase in un luogo sicuro. L’archivio non la memorizza e non puoi reimpostarla tramite il tuo account. La ricevuta non apre l’archivio.

Conserva separatamente il valore SHA-256 restituito. Trasferisci sulla chiavetta USB solo il file cifrato `Brain.tlbrain`. Mantieni il database di lavoro sul disco locale.

### Ripristina il progetto e aprilo offline

Sul secondo dispositivo sostituisci `HASH` con il valore SHA-256 salvato e `NEW_HOME` con una nuova cartella all’interno di una directory locale protetta. Inserisci la frase segreta quando richiesto.

```sh
python3 -IB portable.py restore Brain.tlbrain "NEW_HOME" --sha256 HASH
```

Apri `NEW_HOME/reader/index.html` e scegli italiano, inglese o russo. Per verificare le ricevute apri `NEW_HOME/reader/verify.html`, seleziona `audit.json` nella stessa cartella e premi Verifica tutto. Per un controllo indipendente usa `portable-viewer.html` da una copia attendibile del client ottenuta separatamente. I file ripristinati sono leggibili. Proteggi la cartella e continua a lavorare su una sola copia aggiornata.

### Verifica l’archivio dal terminale

Per controllare direttamente l’archivio originale, indica in `TIMELAYER_VERIFIER` il percorso di una copia indipendente di `tl-net-verify` e in `TIMELAYER_TRUST` la cartella del profilo attendibile TLNET01. Sostituisci `HASH` con lo stesso valore SHA-256.

```sh
python3 -IB portable.py verify Brain.tlbrain --sha256 HASH
```

Il valore SHA-256 salvato copre l’intero archivio. Le ricevute confermano i dati registrati. Le modifiche alla wiki sono prive di firma. Verifica l’esecuzione presso il destinatario.

### Proteggi uno ZIP di progetto esistente

Usa `protect` solo per una copia completa di Second Brain. Lo ZIP di un singolo incarico non può essere convertito in un progetto. Sostituisci `HASH` con il valore SHA-256 originale di `Brain.zip`.

```sh
python3 -IB portable.py protect Brain.zip New.tlbrain --sha256 HASH
```

Imposta la frase segreta quando richiesto. Lo ZIP originale rimane in chiaro nella stessa posizione. Conservalo separatamente in un luogo sicuro. Per ripristinare `New.tlbrain` usa questo nome e il nuovo valore SHA-256 restituito da `protect`.

Gli ZIP esistenti rimangono leggibili e in chiaro. Per creare una nuova copia in chiaro usa `python3 -IB portable.py save "HOME_DIR" Brain.zip --plain`. Senza `--plain` il programma rifiuta il salvataggio in ZIP. Lo ZIP dell’incarico generato con `export` rimane in chiaro. Condividilo solo con chi è incaricato della verifica.
