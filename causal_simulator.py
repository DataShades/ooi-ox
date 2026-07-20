#!/usr/bin/env python3
"""
oxexp-causal-simulator — Stage 1 Automation & Ontological Test Suite
====================================================================
A deterministic API harness that drives the SoA `/compute` endpoint directly
(bypassing the UI) to establish the baseline metabolic + geometric signatures of
the Causal ALU (`oxexp-causal-set`) *before* Stage 2 endothermic mass is exercised
in anger.  It is the sibling of `swarm_simulator.py` (which drives the gateway);
this one drives the ALU.

Capabilities
------------
  * Temporal precision — injections paced on an **absolute monotonic schedule**
    (fire i at t0 + i·interval) so cumulative drift never creeps; millisecond
    intervals are honoured.  (Hooking straight to the VDF ratchet tick would need
    the SoA to expose a tick signal — out of scope; ms pacing is the substitute.)
  * Spatial multiplexing — N distinct `[EXO]` actors fired **concurrently** (one
    thread each, mimicking independent QR-ingress sessions) to probe topological
    expansion + cross-actor isolation.
  * Automated assertion — every response is checked against the **deterministic
    ground truth** (the in-process `daemon.causal_alu` resolver when importable,
    else a static truth table), and Profile D reads the `OOI_CKAN_DUMMY_DIR`
    payload to assert causal-memory persistence.

Profiles (--profiles A,B,C,D ; default all)
  A  Triadic Baseline   — 10 alternating AND(1,1)/OR(1,0), 2 s apart; 0 ruptures.
  B  Exhaust Valve      — 10 XOR(1,1) at 50 ms; 10 quadratic + 10 bounded ruptures,
                          the experiment survives (ruptures scoped to the op tunnel).
  C  Concurrent Friction— AND(1,1) ‖ NOT(1) fired simultaneously; each resolves to
                          its own deterministic regime (no causal cross-contamination).
  D  Cycle Boundary     — fire exactly cycle_size ops; the proof set is written to
                          the dummy CKAN node with an unbroken seq ledger.

Output
  A consolidated JSON report (avg drag, rupture counts, regime distributions,
  failures) — the mathematical "ground truth" snapshot of the engine's state.

Prereqs: a running SoA (default http://localhost:8000) reachable from this host,
and (for Profile D's payload assertion) filesystem access to OOI_CKAN_DUMMY_DIR.
When the `[EXO]` boundary is armed, set OOI_BOUNDARY_TOKEN (the admin calls use it).

    python causal_simulator.py                       # all profiles, spec pacing
    python causal_simulator.py --profiles B,C --quick # fast smoke
    python causal_simulator.py --report ground_truth.json
"""

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

# Ground truth: the in-process resolver, if this host has the package (it is the
# same code the SoA runs, so its outputs — including sheared_membrane_hash — are
# bit-identical).  Falls back to a static truth table when not importable.
sys.path.insert(0, str(Path(__file__).resolve().parent / "ooi_network"))
try:
    from daemon import causal_alu as _alu
except Exception:                                              # noqa: BLE001
    _alu = None

SLUG = "causal_set"
DEFAULT_SOA = os.environ.get("OOI_SOA_URL", "http://localhost:8000").rstrip("/")
TOKEN = os.environ.get("OOI_BOUNDARY_TOKEN", "")
DEFAULT_DUMMY = str(Path(__file__).resolve().parent / "ooi_network" / "ckan_dummy")
DUMMY_DIR = os.environ.get("OOI_CKAN_DUMMY_DIR") or DEFAULT_DUMMY   # empty env -> default

# Static fallback truth table (result, regime) — used only when daemon.causal_alu
# can't be imported.  Mirrors the resolver's (operator, regime) lookup.
_TRUTH = {
    ("AND", (1, 1)): (1, "triadic"), ("AND", (1, 0)): (0, "dyadic"), ("AND", (0, 0)): (0, "unit"),
    ("OR", (1, 1)): (1, "dyadic"), ("OR", (1, 0)): (1, "dyadic"), ("OR", (0, 0)): (0, "unit"),
    ("XOR", (1, 1)): (0, "quadratic"), ("XOR", (1, 0)): (1, "dyadic"), ("XOR", (0, 0)): (0, "unit"),
    ("NOT", (1,)): (0, "quadratic"), ("NOT", (0,)): (1, "dyadic"),
}


def ground_truth(op, operands):
    """Deterministic expected outcome for (op, operands)."""
    if _alu is not None:
        o = _alu.resolve(op, list(operands))
        return {"result": o["result"], "regime": o["regime"],
                "sheared": o["sheared_membrane_hash"]}
    result, regime = _TRUTH.get((op, tuple(operands)), (None, None))
    # "*" = expect *some* non-empty hash (we can't predict it without the resolver).
    return {"result": result, "regime": regime,
            "sheared": "*" if regime == "quadratic" else None}


# ── SoA client ────────────────────────────────────────────────────────────────

class SoA:
    def __init__(self, url):
        self.url = url
        self._c = httpx.Client(timeout=30.0)

    def _admin_headers(self):
        h = {"Content-Type": "application/json"}
        if TOKEN:
            h["Authorization"] = f"Bearer {TOKEN}"
        return h

    def reachable(self) -> bool:
        try:
            return self._c.get(f"{self.url}/experiments/available", timeout=5.0).status_code == 200
        except Exception:                                      # noqa: BLE001
            return False

    def enable(self, slug=SLUG):
        self._c.post(f"{self.url}/admin/experiments/{slug}/enable", headers=self._admin_headers())

    def grant(self, slug=SLUG):
        self._c.put(f"{self.url}/admin/experiments/{slug}/grants", headers=self._admin_headers(),
                    json={"grants": {"stage": {"mode": "open"},
                                     "max_operand": {"mode": "bounded", "bounds": {"min": 0, "max": 64}},
                                     "cycle_size": {"mode": "open"}}})

    def genesis(self, stage="logic", max_operand=1, cycle_size=1000) -> str:
        r = self._c.post(f"{self.url}/admin/experiment/genesis", headers=self._admin_headers(),
                         json={"slug": SLUG, "settings": {"stage": stage,
                                                          "max_operand": max_operand,
                                                          "cycle_size": cycle_size}})
        r.raise_for_status()
        return r.json()["experiment_id"]

    def retire(self, eid):
        try:
            self._c.post(f"{self.url}/admin/experiment/{eid}/retire", headers=self._admin_headers())
        except Exception:                                      # noqa: BLE001
            pass

    def compute(self, eid, op, operands) -> dict:
        r = self._c.post(f"{self.url}/experiments/{eid}/compute",
                         json={"operator": op, "operands": list(operands)})
        return r.json()

    def alive(self, eid) -> bool:
        try:
            return self._c.get(f"{self.url}/experiments/{eid}").status_code == 200
        except Exception:                                      # noqa: BLE001
            return False


def fresh_experiment(soa: SoA, stage="logic", max_operand=1, cycle_size=1000) -> str:
    """Enable + grant + genesis a clean causal_set instance for a profile."""
    soa.enable()
    soa.grant()
    return soa.genesis(stage=stage, max_operand=max_operand, cycle_size=cycle_size)


def assert_match(resp, op, operands, failures, idx=None):
    """Check one /compute response against the deterministic ground truth."""
    gt = ground_truth(op, operands)
    tag = f"{op}{tuple(operands)}" + (f"#{idx}" if idx is not None else "")
    if resp.get("result") != gt["result"]:
        failures.append(f"{tag}: result {resp.get('result')} != {gt['result']}")
    if resp.get("regime") != gt["regime"]:
        failures.append(f"{tag}: regime {resp.get('regime')} != {gt['regime']}")
    sh = resp.get("sheared_membrane_hash")
    if gt["sheared"] is None and sh:
        failures.append(f"{tag}: unexpected rupture ({sh[:12]}…)")
    if gt["regime"] == "quadratic" and not sh:
        failures.append(f"{tag}: expected a rupture, none recorded")
    if _alu is not None and gt["sheared"] and sh != gt["sheared"]:
        failures.append(f"{tag}: sheared hash mismatch vs ground truth")


# ── Pacing — fire on an absolute monotonic schedule (no drift) ────────────────

def _sleep_until(deadline):
    while True:
        rem = deadline - time.monotonic()
        if rem <= 0:
            return
        time.sleep(rem if rem < 0.005 else rem * 0.5)


def fire_sequence(soa, eid, ops, interval, failures):
    """Fire `ops` = [(operator, operands), …] paced `interval` s apart (absolute
    schedule).  Returns the list of responses."""
    responses, t0 = [], time.monotonic()
    for i, (op, operands) in enumerate(ops):
        _sleep_until(t0 + i * interval)
        resp = soa.compute(eid, op, operands)
        assert_match(resp, op, operands, failures, idx=i)
        responses.append(resp)
    return responses


def fire_concurrent(soa, eid, actors):
    """Fire all `actors` = [(operator, operands), …] simultaneously (one thread
    each).  Returns responses in actor order."""
    with ThreadPoolExecutor(max_workers=len(actors)) as ex:
        futs = [ex.submit(soa.compute, eid, op, operands) for op, operands in actors]
        return [f.result() for f in futs]


def _summary(responses):
    regimes, drags, ruptures = {}, [], 0
    for r in responses:
        rg = r.get("regime")
        regimes[rg] = regimes.get(rg, 0) + 1
        if r.get("drag") is not None:
            drags.append(r["drag"])
        if r.get("sheared_membrane_hash"):
            ruptures += 1
    avg_drag = round(sum(drags) / len(drags), 3) if drags else None
    return {"regimes": regimes, "avg_drag": avg_drag, "ruptures": ruptures}


# ── Profiles ──────────────────────────────────────────────────────────────────

def profile_a(soa, spacing):
    """Triadic Baseline — sequential, spaced; 0 ruptures; establish baseline drag."""
    failures = []
    eid = fresh_experiment(soa, stage="logic", cycle_size=1000)
    seq = [("AND", (1, 1)), ("OR", (1, 0))]
    ops = [seq[i % 2] for i in range(10)]
    resp = fire_sequence(soa, eid, ops, spacing, failures)
    s = _summary(resp)
    if s["ruptures"] != 0:
        failures.append(f"expected 0 ruptures, saw {s['ruptures']}")
    soa.retire(eid)
    return {"name": "Triadic Baseline (sequential)", "ops": len(ops),
            "spacing_s": spacing, **s, "passed": not failures, "failures": failures}


def profile_b(soa, interval):
    """Exhaust Valve — rapid XOR(1,1); 10 quadratic + 10 bounded ruptures; survive."""
    failures = []
    eid = fresh_experiment(soa, stage="logic", cycle_size=1000)
    resp = fire_sequence(soa, eid, [("XOR", (1, 1))] * 10, interval, failures)
    s = _summary(resp)
    if s["regimes"].get("quadratic", 0) != 10:
        failures.append(f"expected 10 quadratic, saw {s['regimes'].get('quadratic', 0)}")
    if s["ruptures"] != 10:
        failures.append(f"expected 10 ruptures, saw {s['ruptures']}")
    # Determinism: every XOR(1,1) shears the SAME membrane (fresh triad from genesis).
    hashes = {r.get("sheared_membrane_hash") for r in resp if r.get("sheared_membrane_hash")}
    if len(hashes) > 1:
        failures.append(f"XOR(1,1) sheared hash is non-deterministic ({len(hashes)} distinct)")
    # Bounded: the experiment survives the rupture storm and still computes.
    if not soa.alive(eid):
        failures.append("experiment collapsed — ruptures were NOT bounded to the op tunnel")
    post = soa.compute(eid, "AND", (1, 1))
    if post.get("regime") != "triadic":
        failures.append("post-storm AND(1,1) did not resolve triadic (substate damaged)")
    soa.retire(eid)
    return {"name": "Exhaust Valve (rapid fire)", "ops": 10, "interval_ms": int(interval * 1000),
            **s, "deterministic_shear": len(hashes) == 1,
            "sheared_membrane_hash": next(iter(hashes), None),
            "survived_storm": post.get("regime") == "triadic",
            "passed": not failures, "failures": failures}


def profile_c(soa, rounds):
    """Concurrent Spatial Friction — AND(1,1) ‖ NOT(1) simultaneously; no bleed."""
    failures = []
    eid = fresh_experiment(soa, stage="logic", cycle_size=1000)
    actors = [("AND", (1, 1)), ("NOT", (1,))]
    all_resp = []
    for _ in range(rounds):
        resp = fire_concurrent(soa, eid, actors)
        for (op, operands), r in zip(actors, resp):
            assert_match(r, op, operands, failures)   # each actor matches ITS own ground truth
        all_resp += resp
    soa.retire(eid)
    s = _summary(all_resp)
    return {"name": "Concurrent Spatial Friction", "ops": len(all_resp),
            "rounds": rounds, "actors": ["AND(1,1)", "NOT(1)"], **s,
            "passed": not failures, "failures": failures}


def profile_d(soa, cycle_size):
    """Cycle Boundary Flush — fire exactly cycle_size ops; assert the dummy-CKAN
    proof set is a full, unbroken seq ledger (causal-memory persistence)."""
    failures = []
    eid = fresh_experiment(soa, stage="logic", cycle_size=cycle_size)
    seq = [("AND", (1, 1)), ("OR", (1, 0))]
    last = None
    for i in range(cycle_size):
        last = soa.compute(eid, *seq[i % 2])
    if not (last or {}).get("cycle_complete"):
        failures.append("cycle did not complete on the cycle_size-th operation")
    ckan = (last or {}).get("ckan") or {}
    if ckan.get("ckan") != "simulated":
        failures.append(f"proof not published to the simulated CKAN node (got {ckan.get('ckan')})")
    # Assert the dummy CKAN node received a full, unbroken proof ledger.  Read the
    # exact path the SoA reported (its OOI_CKAN_DUMMY_DIR), not a reconstruction.
    pkg_path = Path(ckan["package_path"]) if ckan.get("package_path") \
        else Path(DUMMY_DIR) / f"{SLUG}-{eid}.json"
    records = None
    if not pkg_path.exists():
        failures.append(f"proof file not found at the dummy node: {pkg_path}")
    else:
        records = json.loads(pkg_path.read_text(encoding="utf-8")).get("manifest", {}).get("records", [])
        if len(records) != cycle_size:
            failures.append(f"proof has {len(records)} records, expected {cycle_size}")
        seqs = sorted(r.get("seq") for r in records)
        if seqs != list(range(cycle_size)):
            failures.append("causal ledger is broken — proof seq is not 0..cycle_size-1 contiguous")
    soa.retire(eid)
    return {"name": "Cycle Boundary Flush", "ops": cycle_size, "cycle_size": cycle_size,
            "ckan": ckan, "proof_path": str(pkg_path),
            "proof_records": (len(records) if records is not None else 0),
            "passed": not failures, "failures": failures}


# ── Report assembly ─────────────────────────────────────────────────────────

def _ground_truth_block():
    samples = [("AND", (1, 1)), ("OR", (1, 0)), ("NOT", (1,)), ("XOR", (1, 1)), ("XOR", (1, 0))]
    return {f"{op}{tuple(o)}": ground_truth(op, o) for op, o in samples}


def run(profiles, soa_url, spacing, interval, rounds, cycle_size):
    soa = SoA(soa_url)
    if not soa.reachable():
        print(f"[causal-sim] SoA not reachable at {soa_url} - start it first.", file=sys.stderr)
        return None
    runners = {"A": lambda: profile_a(soa, spacing),
               "B": lambda: profile_b(soa, interval),
               "C": lambda: profile_c(soa, rounds),
               "D": lambda: profile_d(soa, cycle_size)}
    results = {}
    for p in profiles:
        print(f"[causal-sim] running Profile {p} ...")
        results[p] = runners[p]()
        status = "PASS" if results[p]["passed"] else "FAIL"
        print(f"[causal-sim] Profile {p} - {status}"
              + ("" if results[p]["passed"] else "  " + "; ".join(results[p]["failures"])))
    report = {
        "generated_at": time.time(),
        "soa_url": soa_url,
        "ground_truth_source": "in-process resolver" if _alu else "static truth table",
        "ground_truth": _ground_truth_block(),
        "profiles": results,
        "summary": {
            "profiles_run": len(results),
            "profiles_passed": sum(1 for r in results.values() if r["passed"]),
            "profiles_failed": sum(1 for r in results.values() if not r["passed"]),
            "total_ops": sum(r.get("ops", 0) for r in results.values()),
            "total_ruptures": sum(r.get("ruptures", 0) for r in results.values()),
        },
    }
    return report


def main():
    ap = argparse.ArgumentParser(description="Causal ALU Stage 1 ontological test suite.")
    ap.add_argument("--profiles", default="A,B,C,D", help="comma list of A,B,C,D")
    ap.add_argument("--soa-url", default=DEFAULT_SOA)
    ap.add_argument("--report", default="causal_sim_report.json")
    ap.add_argument("--quick", action="store_true",
                    help="shrink pacing + cycle for a fast smoke (defaults match the spec)")
    ap.add_argument("--seq-spacing", type=float, default=2.0, help="Profile A spacing (s)")
    ap.add_argument("--rapid-interval", type=float, default=0.05, help="Profile B interval (s)")
    ap.add_argument("--rounds", type=int, default=5, help="Profile C concurrent rounds")
    ap.add_argument("--cycle-size", type=int, default=64, help="Profile D cycle size")
    args = ap.parse_args()

    spacing, interval, cycle_size = args.seq_spacing, args.rapid_interval, args.cycle_size
    if args.quick:
        spacing, interval, cycle_size = 0.05, 0.02, 8

    profiles = [p.strip().upper() for p in args.profiles.split(",") if p.strip()]
    report = run(profiles, args.soa_url, spacing, interval, args.rounds, cycle_size)
    if report is None:
        return 2

    Path(args.report).write_text(json.dumps(report, indent=2), encoding="utf-8")
    s = report["summary"]
    print(f"\n[causal-sim] {s['profiles_passed']}/{s['profiles_run']} profiles passed | "
          f"{s['total_ops']} ops | {s['total_ruptures']} ruptures | report -> {args.report}")
    return 0 if s["profiles_failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
