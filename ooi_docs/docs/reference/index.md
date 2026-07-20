# Reference — CKAN dataset schemas

!!! note "Stub — generated from the connector"
    The OOI publishes experiment state to CKAN as open datasets. These are the **exact
    manifest shapes** (from `ooi_network/daemon/ckan_publish.py`) so third parties can build
    analytical tools, dashboards, and offline verifiers against the public datasets. *(Review
    item B.)*

## Common envelope

Every manifest shares:

```json
{
  "experiment_id": "exp_…",
  "slug": "…",
  "title": "…",
  "kind": "…",
  "generated_at": 0.0,
  "count": 0,
  "records": []          // or "rows" for the relativity dataset
}
```

## Kinds

| `kind` | published by | row shape |
|---|---|---|
| `causal_alu_proof` | Causal ALU on cycle | `{seq, operator, operands, result, regime, sheared_membrane_hash}` |
| `causal_history_topology` | Causal History on confinement | `{seq, address, op_ref, kind, result, regime, remainder, prime, causal_parents, impedance, witness, fdv_status}` |
| `holographic_relativity_dataset` | the δ-sweep export | `rows`: `{delta, ticks_b, entropy}` + a `parameters` header (seeds, range, mode) |
| `reconstructed_time` | Reconstructed Time on cycle | `{minute_index, image_hash, image_url, timestamp}` |

The manifest JSON is uploaded as a **file resource** on the dataset (not inline records), so a
consumer downloads one JSON blob per cycle. Datasets carry the auth header / org / license set
by the server (see the SysAdmin guide).

*(A SoA API reference — the public + `[EXO]` endpoints — belongs here too; TBD.)*
