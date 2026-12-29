# TL-Agent · Workflow drafts and task receipts

[Русский](README.ru.md) · [Italiano](README.it.md)

Use `tl_agent.py` to review an offline draft. Use `agent_run.py` to record observed results. Your application still performs the actions.

[Download R17.7](https://timelayer-os.com/downloads/TL-Agent.zip) · [Snapshot guide](https://timelayer-os.com/docs/second-brain/#portable) · [Task receipts](R17.en.md)

## Two ways to take your work with you

**For a reviewer** · Follow the [task guide](R17.en.md). Choose one receipt for the task or one per step. When `export_ready=true`, run `export`. The task ZIP is unencrypted and includes records by default. Check its contents and share it only with the designated reviewer.

**For your own use** · [Save an encrypted snapshot](#portable). Move the entire project in `Brain.tlbrain`. Keep the passphrase and the original SHA-256 separately. A receipt cannot unlock the archive.

**After a lost response** · Keep the original ID. For an already submitted task request, use `python3 -ISB agent_run.py --home "$DIR" sync` without `--issue`. For a pending single event, use `python3 -ISB second_brain.py --home "$DIR" sync ID` without a balance option. Never repeat the original action to recover proof.

## Offline workflow builder

Turn an ordered list of steps into a JSON draft for design review. The sample
models a report with two possible paths. Both end at human review. The builder
lists the paths and leaves the choice to the reviewer.

## Try it

Use **Python 3.9+** for [tl_agent.py](tl_agent.py). Run the commands offline from the directory containing the script and [example.json](example.json). The standard library is sufficient. Choose an output name that does not exist.

```sh
python3 tl_agent.py build example.json draft.json
python3 tl_agent.py inspect draft.json
```

`build` creates `draft.json`. `inspect` checks the draft for internal consistency and prints the route.

```text
sample_report | 4 steps | 4 edges
read_sample -> summarize, flag_gap  [Read the sample totals]
summarize -> review  [Draft a summary]
flag_gap -> review  [Describe missing totals]
review -> (end)  [Request human review]
Execution: STOP (draft only, no action rights)
```

## Design a route

Edit a copy of [example.json](example.json). Use UTF-8 and keep the field names.

- Give the plan a `topology_id` and a nonempty `steps` array. The first step is the entry.
- Each step has a unique `id`, a printable `label` and a `next` array.
  IDs start with a lowercase ASCII letter and contain up to 64 lowercase ASCII letters, digits or underscores.
- List distinct successors that appear later in the file. Use `[]` for an end.
  Every step must be reachable from the entry. Branches and merges are supported.

Inspection checks consistency. Authorship is outside its scope.
The draft builder `tl_agent.py` never runs steps or issues receipts. Execution stays at `STOP` even
after receipt verification. Exit 0 means the requested checks succeeded.
Invalid data or an existing output file returns 1.

## Local status

Run from the directory containing the receiver's trusted SQLite store.
Set `TL_AGENT` to the script directory. Supply the saved request ID and body
SHA-256 as 32 and 64 lowercase hex digits respectively.

```sh
python3 "${TL_AGENT:?}/tl_agent.py" status receiver.db "${REQUEST_ID:?}" "${EXPECTED_SHA256:?}"
```

The command reads the `receipts` and `reports` tables and prints JSON.
Exit codes are 0 for `APPLIED`, 3 for `DECLINED` and 4 for `UNKNOWN`.
For `UNKNOWN`, only read status using the original request ID and saved SHA-256. Never repeat the action or invent a new ID. The JSON always reports `receipt` as `UNCONFIRMED` and `retry` as `false`.

## Optional receipt verification

The local check above needs only Python. To check a receipt, supply all three
options together. Set `VERIFIER` to the absolute path of an independently
trusted [tl-net-verify](https://github.com/TimeLayer-OS/timelayer-verifier).
Never run executables from the received package.

- `RECEIPT` contains `response.txt`.
- Populate a separate `TRUST` directory from a trusted source with `genesis.bin`,
  `pq.roster`, `network.hex`, `genesis_pin.hex` and `pin.hex`. Each `.hex` file
  contains one 64-digit hexadecimal value.

```sh
python3 tl_agent.py inspect draft.json \
  --receipt-dir "${RECEIPT:?}" --trust-dir "${TRUST:?}" --verifier "${VERIFIER:?}"
```

After local validation, the verifier receives a private temporary copy of
the exact bytes of `draft.json`. Even line endings affect SHA-256.
Success requires exit 0 and the single line `TL_NETWORK_VERIFIED` on verifier
stdout. The Python script reports receipt success on stderr.

## R17 task journal

[One ZIP for an agent task](R17.en.md) · [Одно поручение агента в одном ZIP](R17.ru.md) · [Un solo ZIP per l’incarico di un agente](R17.it.md)

**R17.7** · Use `agent_run.py` with Python 3.10+. For `start`, set `--home` to a new path outside the code. Leave the last directory for `start` to create. Keep that path and mode throughout.

- With `--mode run --count 2`, record both events locally. One receipt covers the pair after the final event. In `steps`, wait for verification before the next action.
- `plan`, `start`, `record` and `status` use no quota. For a new task, select `--quota free`, `--quota paid` or `--quota free_then_paid` in both `agent_run.py plan` and `agent_run.py start`. To request a receipt explicitly, use the matching `sync --issue free`, `sync --issue paid` or `sync --issue free_then_paid`. The maximum is one receipt for the whole task in `run` or one per step in `steps`.
- With explicit approval, `free_then_paid` uses Free first. It can draw on your existing paid balance only when confirmed operations have exhausted the daily or monthly Free allowance. No automatic purchase or top-up. A 429 response, lost connection or pending request alone never authorises paid issuance.
- Unknown outcome? Only read the status by the original ID. Never repeat the action. For an already submitted request, use `sync` without `--issue` in the same `--home`. Halt at `STOP`.
- In `status --report` and the portable reader, `pending` counts receipts still needed. `without_reservation` counts requests not submitted yet. For `lookup_only`, run `sync` without `--issue` to check the existing request.
- Export when `export_ready` is true. Use `repair-local` only for items listed in `repair_local`. Restore an older snapshot into a new directory to refresh the reader. The original archive stays unchanged.
- If the first receipt response is lost, run `sync` without `--issue` in the same `--home`. It checks the original request ID without issuing another receipt, even if later steps have not yet been submitted. Once the first result is confirmed, only an explicit `sync --issue` with the original quota can submit those steps.
- In saved and restored copies, the system summary follows the page language. Your entries stay in their original language.
- Run `python3 -ISB agent_run.py --home "$DIR" status --report` using the original journal path. The `requests` list gives the receipt request ID (`request_id`) and SHA-256 (`action_hex`) for each step or the closed task. Use these for reconciliation. The task ID (`run_id`) identifies the whole journal.

### Single events in Second Brain

For one new event in `second_brain.py`, choose a single balance option. `--free` uses Free only. `--paid` spends from the purchased balance only. To allow Free first with paid fallback, use `record --receipt --free-then-paid` with the event on stdin **or** `sync ID --free-then-paid` for an existing `local` event with a known outcome. Replace `ID` with the event ID from `history`. Each event can use at most one receipt. If a response is lost, check `history`. For `pending`, use only `sync ID` in the original project without any balance option.

## Source and license

Adapted from the topology and policy types in TL-Agent 0.2.0 and its Python bundle
validator. This edition adds an offline builder, a self-contained draft format and
a synthetic example. Copyright 2026 TimeLayer. [Apache License 2.0](LICENSE).

<a id="portable"></a>

## Move a project in an encrypted snapshot

Keep a separate working directory for each shop, employee or agent. The snapshot contains the entire project database, including every note and revision, the journal, receipts and pending request IDs. External attachments and account settings stay on the original device.

Optional `--agent NAME` stops the export if the journal contains an event by another agent. All notes remain in the snapshot. Corporate mode is not available yet.

### Prepare both devices

Install Python 3.10+ and the client on each device. In an active virtual environment, install the library with Argon2id and AES-256-GCM support before going offline.

```sh
python3 -m pip install 'cryptography>=44'
```

Run the commands below from the extracted client directory with the environment active. Saving, restoring and checking existing receipts work offline without an API key or a new receipt.

### Save a private copy

Pause writes. Replace `HOME_DIR` with the journal directory. For TL-Agent use the entire task directory, including its `brain` folder. Choose a new output file outside that directory. The `.tlbrain` format uses encryption by default.

```sh
python3 -IB portable.py save "HOME_DIR" Brain.tlbrain --lang en
```

At the hidden terminal prompts, enter a separate passphrase of at least 16 characters twice. Keep it safe. The archive does not store it, and your account cannot reset it. A receipt cannot unlock the file.

Keep the printed SHA-256 separately. Copy only the encrypted `Brain.tlbrain` to the USB drive. Keep the live database on local storage.

### Restore and read offline

On the other device, replace `HASH` with the saved SHA-256 and `NEW_HOME` with a new directory inside a protected local folder. Enter the passphrase when prompted.

```sh
python3 -IB portable.py restore Brain.tlbrain "NEW_HOME" --sha256 HASH
```

Open `NEW_HOME/reader/index.html` to read the wiki in English, Italian or Russian. Open `NEW_HOME/reader/verify.html`, select `audit.json` from the same directory and click Verify all. For an independent check, use `portable-viewer.html` from a separate trusted client. The restored files are readable locally. Protect the directory and continue working from one current copy.

### Verify the archive from the terminal

To check the original archive directly, configure an independently obtained `tl-net-verify` executable and the trusted TLNET01 profile with `TIMELAYER_VERIFIER` and `TIMELAYER_TRUST`. Use the same saved `HASH`.

```sh
python3 -IB portable.py verify Brain.tlbrain --sha256 HASH
```

The saved SHA-256 covers the entire archive. Receipts cover the recorded data. Wiki edits are unsigned. Confirm execution with the receiving system.

### Protect an existing project ZIP

Use `protect` only for a complete Second Brain snapshot. A task ZIP cannot be converted into a project. Replace `HASH` with the original SHA-256 of `Brain.zip`.

```sh
python3 -IB portable.py protect Brain.zip New.tlbrain --sha256 HASH
```

Set the passphrase when prompted. The original ZIP stays in place and remains unencrypted. Store it separately in a secure location. To restore `New.tlbrain`, use that filename and the new SHA-256 printed by `protect`.

Existing ZIP files remain readable and unencrypted. Creating an unencrypted snapshot requires `python3 -IB portable.py save "HOME_DIR" Brain.zip --plain`. Without `--plain` the program refuses a new ZIP snapshot. The separate task ZIP created with `export` is unencrypted. Share it only with the designated reviewer.
