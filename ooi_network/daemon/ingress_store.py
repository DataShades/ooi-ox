"""
[EXO] Ingress Ontological Anchor — immutable physics history (Alpha v6)
=======================================================================
PostgreSQL here is NOT an application database.  It does not track users,
sessions, identities, or private relational state.  Its sole responsibility is
to preserve the *honest reality* of the [ENDO] substrate — the immutable
ontological path that external observers anchor their own verification against.

Tables are named for the **physics of the system, not the identities of users**:
    ledger_epochs       — epoch boundary resets (genesis seed, ledger file)
    domain_columns      — history of generated State-Space Domain Columns
    topological_drag    — per-stratum systemic friction time-series
    graft_prune_events  — structural lock/sever trajectories on the matrix

Gracefully optional: when `DATABASE_URL` is unset or unreachable, every call is a
silent no-op (mirrors the [EXO] "boundary disarmed" pattern), so local dev runs
with no Postgres and the EC2 deployment persists.  Append-only; never mutated.
"""

import json
import logging
import os
from typing import List, Optional

log = logging.getLogger("ingress_store")

_DDL = (
    """CREATE TABLE IF NOT EXISTS ledger_epochs (
        id           BIGSERIAL PRIMARY KEY,
        started_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
        genesis_seed TEXT,
        ledger_file  TEXT UNIQUE
    )""",
    """CREATE TABLE IF NOT EXISTS domain_columns (
        id               BIGSERIAL PRIMARY KEY,
        observed_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
        domain_column    TEXT,
        resolution_space TEXT,
        vdf_vector       JSONB,
        payload          JSONB
    )""",
    """CREATE TABLE IF NOT EXISTS topological_drag (
        id           BIGSERIAL PRIMARY KEY,
        sampled_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
        pi_spigot    REAL,
        game_of_life REAL,
        chaos_map    REAL,
        prime_sieve  REAL,
        systemic     REAL
    )""",
    """CREATE TABLE IF NOT EXISTS graft_prune_events (
        id             BIGSERIAL PRIMARY KEY,
        occurred_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
        group_name     TEXT,
        node_signature TEXT,
        event_type     TEXT,
        coordinates    JSONB
    )""",
)

_conn = None
_enabled = False
_initialised = False
_last_domain_column: Optional[str] = None
_last_ledger_file: Optional[str] = None


def init() -> bool:
    """Lazily connect and ensure the schema.  Returns True if persistence is on."""
    global _conn, _enabled, _initialised
    if _initialised:
        return _enabled
    _initialised = True

    url = os.environ.get("DATABASE_URL")
    if not url:
        log.info("[EXO] ingress anchor: DATABASE_URL unset — Postgres disabled (dev mode)")
        return False
    try:
        import psycopg   # lazy: importing this module never requires psycopg
        _conn = psycopg.connect(url, autocommit=True)
        with _conn.cursor() as cur:
            for ddl in _DDL:
                cur.execute(ddl)
        _enabled = True
        log.info("[EXO] ingress anchor: connected to Postgres; physics schema ensured")
    except Exception as exc:   # noqa: BLE001 — degrade gracefully on any failure
        log.warning("[EXO] ingress anchor: Postgres unavailable (%s) — disabled", exc)
        _conn = None
        _enabled = False
    return _enabled


def persist(result: dict, state: dict, events: Optional[List[dict]] = None) -> None:
    """Append the current substrate physics to the anchor.  No-op when disabled.

    Writes (per dashboard interval): a new epoch row when the ledger file rotates,
    a domain_columns row when the column changes, one topological_drag sample, and
    a graft_prune_events row for each NODE_GRAFT / NODE_PRUNE seen this cycle.
    """
    global _last_domain_column, _last_ledger_file
    if not _initialised:
        init()
    if not _enabled or _conn is None:
        return
    try:
        with _conn.cursor() as cur:
            # Epoch boundary reset (new ledger file).
            ledger_file = os.path.basename(state.get("file") or "")
            if ledger_file and ledger_file != _last_ledger_file:
                cur.execute(
                    "INSERT INTO ledger_epochs (genesis_seed, ledger_file) "
                    "VALUES (%s, %s) ON CONFLICT (ledger_file) DO NOTHING",
                    (state.get("genesis_seed"), ledger_file),
                )
                _last_ledger_file = ledger_file

            # Domain-column history (only on change).
            if result["domain_column"] != _last_domain_column:
                cur.execute(
                    "INSERT INTO domain_columns "
                    "(domain_column, resolution_space, vdf_vector, payload) "
                    "VALUES (%s, %s, %s, %s)",
                    (result["domain_column"], result["resolution_space"],
                     json.dumps(result["payload"]["vdf_vector"]),
                     json.dumps(result["payload"])),
                )
                _last_domain_column = result["domain_column"]

            # Systemic / per-stratum drag sample.
            d = result.get("vdf_drag", {})
            cur.execute(
                "INSERT INTO topological_drag "
                "(pi_spigot, game_of_life, chaos_map, prime_sieve, systemic) "
                "VALUES (%s, %s, %s, %s, %s)",
                (d.get("pi_spigot"), d.get("game_of_life"), d.get("chaos_map"),
                 d.get("prime_sieve"), result.get("systemic_drag")),
            )

            # Graft / prune trajectories from this cycle's ledger events.
            for ev in (events or []):
                et = ev.get("event_type")
                if et in ("NODE_GRAFT", "NODE_PRUNE"):
                    cur.execute(
                        "INSERT INTO graft_prune_events "
                        "(group_name, node_signature, event_type, coordinates) "
                        "VALUES (%s, %s, %s, %s)",
                        (ev.get("group"), ev.get("node_signature"), et,
                         json.dumps(ev.get("coordinates")) if ev.get("coordinates") else None),
                    )
    except Exception as exc:   # noqa: BLE001 — a DB hiccup must never stall the surface
        log.warning("[EXO] ingress anchor write failed: %s", exc)


def is_enabled() -> bool:
    return _enabled
