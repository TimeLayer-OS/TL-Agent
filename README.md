# TL-Agent · Workflow drafts and task receipts

[Русский](README.ru.md) · [Italiano](README.it.md)

Use `tl_agent.py` to review an offline draft. Use `agent_run.py` to record observed results. Your application still performs the actions.

[Download R17.4](https://timelayer-os.com/downloads/TL-Agent.zip) · [Snapshot guide](https://timelayer-os.com/docs/second-brain/#portable) · [Task receipts](R17.en.md)

## Two ways to take your work with you

**For a reviewer** · Follow the [task guide](R17.en.md). Choose one receipt for the task or one per step. When `export_ready=true`, export the task ZIP. It includes records by default. Review them before sharing.

**For your own use** · [Save a private snapshot](#portable). It carries the wiki, page versions, journal, receipt files and pending IDs. Use encrypted storage for USB or cloud copies. The ZIP itself is unencrypted.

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

**R17.4** · Use `agent_run.py` with Python 3.10+. For `start`, set `--home` to a new path outside the code. Leave the last directory for `start` to create. Keep that path and mode throughout.

- With `--mode run --count 2`, record both events locally. One receipt covers the pair after the final event. In `steps`, wait for verification before the next action.
- `plan`, `start`, `record` and `status` use no quota. For a new task, select `--quota free`, `--quota paid` or `--quota free_then_paid` in both `agent_run.py plan` and `agent_run.py start`. To request a receipt explicitly, use the matching `sync --issue free`, `sync --issue paid` or `sync --issue free_then_paid`. The maximum is one receipt for the whole task in `run` or one per step in `steps`.
- With explicit approval, `free_then_paid` uses Free first. It can draw on your existing paid balance only when confirmed operations have exhausted the daily or monthly Free allowance. No automatic purchase or top-up. A 429 response, lost connection or pending request alone never authorises paid issuance.
- Unknown outcome? Only read the status by the original ID. Never repeat the action. For an already submitted request, use `sync` without `--issue` in the same `--home`. Halt at `STOP`.
- Run `python3 -ISB agent_run.py --home "$DIR" status --report` using the original journal path. The `requests` list gives the receipt request ID (`request_id`) and SHA-256 (`action_hex`) for each step or the closed task. Use these for reconciliation. The task ID (`run_id`) identifies the whole journal.

### Single events in Second Brain

For one new event in `second_brain.py`, choose a single balance option. `--free` uses Free only. `--paid` spends from the purchased balance only. To allow Free first with paid fallback, use `record --receipt --free-then-paid` with the event on stdin **or** `sync ID --free-then-paid` for an existing `local` event with a known outcome. Replace `ID` with the event ID from `history`. Each event can use at most one receipt. If a response is lost, check `history`. For `pending`, use only `sync ID` in the original project without any balance option.

## Source and license

Adapted from the topology and policy types in TL-Agent 0.2.0 and its Python bundle
validator. This edition adds an offline builder, a self-contained draft format and
a synthetic example. Copyright 2026 TimeLayer. [Apache License 2.0](LICENSE).

<a id="portable"></a>

## Take a project with you

Keep a separate working directory for each shop, employee, or agent. Save a private snapshot with all events, page revisions, receipt files and pending IDs. Set HOME_DIR to the existing journal directory or the entire TL-Agent run.

Use Python 3.10+ from the extracted client directory. Use the original run folder, not its brain subfolder. Replace NEW_HOME and SHA256 below. Optional `--agent NAME` stops the export if any event belongs to a different agent. It does not filter notes or redact their text. The snapshot includes the project database and may contain private content. External attachments and account settings are not copied. The verifier checks receipt bindings. The original archive hash also covers unsigned notes and the snapshot boundary. Use trusted copies only. Never sync a live SQLite directory via cloud storage.

```sh
python3 -ISB portable.py save "HOME_DIR" Brain.zip --lang en
```

Keep the printed SHA-256 separately. Carry the closed ZIP on a USB drive or store a private encrypted copy in the cloud. The ZIP itself is not encrypted. Unzip locally, open index.html and select English, Italian or Russian. Open verify.html and choose audit.json to check all receipts offline. For an independent check use portable-viewer.html from a separate trusted download.

Restore into a new local directory using the saved digest. Continue from one current copy. No API key is needed to read the snapshot.

```sh
python3 -ISB portable.py restore Brain.zip "NEW_HOME" --sha256 SHA256
```
