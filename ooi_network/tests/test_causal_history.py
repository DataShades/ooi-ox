#!/usr/bin/env python3
"""
Tests for oxexp-causal-history — Causal History, Phase 1 (Alpha 10).

Design: docs/oxexp-causal-history-design.md.  The OPERATE half of the Honest Topology
pairing: it accretes the Causal ALU's resolved-operation stream into an addressed,
drag-weighted causal poset.  Phase 1 = grow + address.

Covers (all pure / in-process — no live server, no SoA):
  * the accretion core (daemon/causal_history): deterministic, lineage-bound addresses;
    impedance accumulates as ontological distance; the prime/residue marker,
  * the plugin: discovery, settings, and the LEAD HYPOTHESIS mechanism — the topology
    confines at `bound` (Bekenstein S = A/4 → 16 by default).

Run from the project root:
    python ooi_network/tests/test_causal_history.py
Exit code 0 = all pass, 1 = failure.
"""

import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

import experiments                                          # noqa: E402
from daemon import causal_history                           # noqa: E402
from daemon import experiment_registry as registry          # noqa: E402

_SEED = "TEST_GENESIS_SEED"


def _op(seq, *, remainder=0, drag=2.0, operator="AND", operands=(1, 1),
        result=1, regime="triadic", witness=None) -> dict:
    return {"seq": seq, "operator": operator, "operands": list(operands),
            "result": result, "regime": regime, "remainder": remainder,
            "sheared_membrane_hash": witness, "drag": drag}


# ── The accretion core ───────────────────────────────────────────────────────

def test_addressed_node_deterministic_and_lineage_bound():
    op0 = _op(0, remainder=1, drag=5.0, operator="DIV", operands=(7, 2), result=3)
    n0 = causal_history.addressed_node([], op0, "exp_src")
    n0b = causal_history.addressed_node([], op0, "exp_src")
    assert n0["address"] == n0b["address"], "addressing must be deterministic"
    assert n0["seq"] == 0 and n0["causal_parents"] == []
    assert n0["prime"] is True                         # remainder 1 != 0 → irreducible residue

    op1 = _op(1, remainder=0, drag=3.0)
    n1 = causal_history.addressed_node([n0], op1, "exp_src")
    assert n1["causal_parents"] == [n0["address"]]     # lineage edge to the parent
    assert n1["prime"] is False
    assert n1["address"] != n0["address"]

    # the SAME op under a DIFFERENT parent → a different address (lineage-bound /
    # unforgeable: you cannot reproduce it without the real parent lineage)
    fake_parent = {**n0, "address": "deadbeefdead"}
    n1_alt = causal_history.addressed_node([fake_parent], op1, "exp_src")
    assert n1_alt["address"] != n1["address"]


def test_impedance_accumulates_as_distance():
    n0 = causal_history.addressed_node([], _op(0, drag=5.0), "s")
    n1 = causal_history.addressed_node([n0], _op(1, drag=3.0), "s")
    n2 = causal_history.addressed_node([n0, n1], _op(2, drag=4.0), "s")
    assert n0["impedance"] == 5.0
    assert n1["impedance"] == 8.0                      # 5 + 3 — cumulative drag down the lineage
    assert n2["impedance"] == 12.0                     # ontological distance from genesis


def test_ordered_nodes_follows_seq():
    recs = {2: {"seq": 2}, 0: {"seq": 0}, 1: {"seq": 1}}
    assert [n["seq"] for n in causal_history.ordered_nodes(recs)] == [0, 1, 2]


# ── The plugin + the lead hypothesis ─────────────────────────────────────────

def test_plugin_discovery_and_settings():
    cls = experiments.get("causal_history")
    assert cls is not None, "oxexp-causal-history must be discovered"
    p = cls()
    assert p.physics_engine == "causal_set"            # rides the ALU stratum, no new engine
    names = {s.name for s in p.settings_schema()}
    assert {"source", "addressing", "bound", "fdv"} <= names
    # LEAD HYPOTHESIS default: Bekenstein S = A/4 = 64/4 = 16
    assert p.default_settings()["bound"] == 16


def test_cycle_confines_at_bound():
    """The lead hypothesis as a mechanism: the topology confines at `bound` (not before)."""
    registry.reset()
    exp = registry.genesis("causal_history", _SEED, envelope=None,
                           settings={"source": "all", "addressing": "lineage",
                                     "bound": 4, "fdv": False})
    assert exp.settings["bound"] == 4
    for i in range(3):
        node = causal_history.addressed_node(
            causal_history.ordered_nodes(exp.records), _op(i), "src")
        ok, err = exp.submit(node)
        assert ok, err
    assert not exp.cycle_complete                       # 3 < bound 4
    node = causal_history.addressed_node(
        causal_history.ordered_nodes(exp.records), _op(3), "src")
    assert exp.submit(node)[0]
    assert exp.cycle_complete and exp.filled == 4       # confines exactly at the bound
    registry.reset()


def test_full_accretion_is_deterministic():
    """Same op stream → identical addressed topology (reproducible honest topology)."""
    stream = [_op(0, remainder=1, operator="DIV", operands=(7, 2), result=3),
              _op(1, drag=3.0), _op(2, remainder=2, operator="DIV", operands=(2, 3), result=0)]

    def _accrete():
        hist = []
        for op in stream:
            hist.append(causal_history.addressed_node(hist, op, "src"))
        return [n["address"] for n in hist]

    assert _accrete() == _accrete()


# ── Phase 2 — Fast Delta Verification ────────────────────────────────────────

def test_fdv_verifies_genuine_and_rejects_tampering():
    """FDV: a genuine node re-arrives (verified); any tamper breaks the address."""
    hist = []
    for op in [_op(0, drag=2.0),
               _op(1, remainder=1, operator="DIV", operands=(7, 2), result=3, drag=3.0)]:
        hist.append(causal_history.addressed_node(hist, op, "src"))
    genuine = hist[-1]
    assert causal_history.verify_delta(hist, genuine)["verified"] is True
    # the genesis node (empty causal_parents) must verify against the GENESIS parent too
    assert causal_history.verify_delta(hist, hist[0])["verified"] is True
    # tampering with the result, witness, remainder, or parent lineage all fail closed
    for tamper in ({"result": 999}, {"witness": "forged"}, {"remainder": 5},
                   {"causal_parents": ["deadbeefdead"]}):
        v = causal_history.verify_delta(hist, {**genuine, **tamper})
        assert v["verified"] is False, ("tamper not caught", tamper, v)


def test_ontological_distance_is_impedance_gap():
    hist = []
    for op in [_op(0, drag=5.0), _op(1, drag=3.0), _op(2, drag=4.0)]:
        hist.append(causal_history.addressed_node(hist, op, "s"))
    a, b = hist[0]["address"], hist[2]["address"]
    assert causal_history.ontological_distance(hist, a, b) == 7.0     # |12.0 - 5.0|
    assert causal_history.ontological_distance(hist, a, "nope") is None


# ── Phase 3 — actor entropy ──────────────────────────────────────────────────

def test_actor_entropy_node_and_kind():
    """A causal actor's echo accretes an 'actor' node: impedance = their voice; the
    witness binds their causal weight; FDV verifies it like any work node."""
    n0 = causal_history.addressed_node([], _op(0, drag=2.0), "alu")
    assert n0["kind"] == "compute"                       # default for ALU work nodes

    wit = causal_history.actor_witness(3, "smile", 7.0, "EXP::chat::x")
    assert wit == causal_history.actor_witness(3, "smile", 7.0, "EXP::chat::x")   # deterministic
    actor_ev = {"kind": "actor", "seq": "echo#3", "operator": "ECHO", "operands": [3],
                "result": 7, "regime": "actor", "remainder": 0, "drag": 7.0,
                "sheared_membrane_hash": wit}
    n1 = causal_history.addressed_node([n0], actor_ev, "EXP::chat::x")
    assert n1["kind"] == "actor" and n1["operator"] == "ECHO" and n1["regime"] == "actor"
    assert n1["prime"] is False                          # no differential residue for actors
    assert n1["impedance"] == round(n0["impedance"] + 7.0, 2)   # impedance += metabolic voice
    # FDV verifies an actor node by relational re-arrival, same as a work node
    assert causal_history.verify_delta([n0, n1], n1)["verified"] is True
    assert causal_history.verify_delta([n0, n1], {**n1, "result": 0})["verified"] is False


def _main() -> int:
    tests = [
        test_addressed_node_deterministic_and_lineage_bound,
        test_impedance_accumulates_as_distance,
        test_ordered_nodes_follows_seq,
        test_plugin_discovery_and_settings,
        test_cycle_confines_at_bound,
        test_full_accretion_is_deterministic,
        test_fdv_verifies_genuine_and_rejects_tampering,
        test_ontological_distance_is_impedance_gap,
        test_actor_entropy_node_and_kind,
    ]
    failures = 0
    for t in tests:
        try:
            t()
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {t.__name__}\n      {exc}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"ERROR {t.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS  {t.__name__}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(_main())
