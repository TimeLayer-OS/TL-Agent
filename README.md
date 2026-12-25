# TL-Agent · Offline workflow builder

[Русский](README.ru.md)

Turn an ordered list of steps into a JSON draft for design review. The sample
models a report with two possible paths. Both end at human review. The builder
lists the paths and leaves the choice to the reviewer.

## Try it

Use Python 3.9 or later from the directory containing [tl_agent.py](tl_agent.py).
The script uses the standard library and runs offline. No install or account is required.

```sh
python3 tl_agent.py build example.json draft.json
python3 tl_agent.py inspect draft.json
```

The first command creates a new file. Pick a fresh output name for each build.
The second command checks the draft for internal consistency and prints the route.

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
The tool never runs steps or issues receipts. Execution stays at `STOP` even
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
Avoid automatic retries when the outcome is unknown. The output always
has `receipt` set to `UNCONFIRMED` and `retry` set to `false`.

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

## Source and license

Adapted from the topology and policy types in TL-Agent 0.2.0 and its Python bundle
validator. This edition adds an offline builder, a self-contained draft format and
a synthetic example. Copyright 2026 TimeLayer. [Apache License 2.0](LICENSE).
