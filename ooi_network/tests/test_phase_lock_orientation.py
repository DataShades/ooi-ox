#!/usr/bin/env python3
"""
Regression test for the CR LDD-Alpha6-001 Spanning-Tree Polarization desync.

The bug: _init_dm oriented every *group* edge of the two anchor groups on the
initiator's side only.  orient_toward() permanently mutates the 4×21 firmware,
so those edges desynchronised from every other peer's mirror copy (the peers
never applied the same mutation) — silently breaking subsequent group-message
verification.

These tests are deterministic and network-free: they drive NodeSession state
directly (no GroupBus, listeners, WebSockets, SoA, or ledger), so they exercise
the real _init_dm / _build_dm_state code path without any timing dependence.

Run from the project root:
    python ooi_network/tests/test_phase_lock_orientation.py
Exit code 0 = all pass, 1 = failure.
"""

import asyncio
import sys
from pathlib import Path

# Put the ooi_network package root on the path (parent of tests/), matching the
# import convention used by run_all.py.
_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from daemon.crypto_core import ChannelConfinement, EdgeCrypto          # noqa: E402
from daemon.gateway import GroupState, NodeSession                # noqa: E402

SEED = "TEST_GENESIS_SEED"
THIRD_PEER = "node_cccccc"   # a sibling group peer that must never be touched


class FakeWS:
    """Minimal stand-in for a websockets connection: records what was sent."""
    def __init__(self):
        self.sent = []

    async def send(self, data):
        self.sent.append(data)


def _new_session():
    sessions: dict = {}
    buses: dict = {}
    ws = FakeWS()
    sess = NodeSession(ws, "http://localhost:8000", {"seed": SEED}, buses, sessions)
    return sess, sessions


def _attach_group(sess: NodeSession, group: str, n: int) -> GroupState:
    """Manually attach a GroupState to a session (no bus / no listener)."""
    cc = ChannelConfinement(group, sess._root_seed, "pi_spigot")
    gs = GroupState(group, cc, asyncio.Queue(), "pi_spigot")
    gs.n = n
    sess._groups[group] = gs
    return gs


def _build_pair_with_sibling():
    """
    Build A and B sharing G1 + G2 with direct bilateral edges (DM-eligible),
    plus a third peer edge on A in G1 only — the sibling edge the DM must not
    disturb.  Both sessions registered in a shared `sessions` registry.
    """
    A, sessions = _new_session()
    B, _ = _new_session()
    # Share one registry between both sessions (DM lookup uses it).
    B._sessions = sessions
    sessions[A.node_id] = A
    sessions[B.node_id] = B

    for group in ("G1", "G2"):
        gsA = _attach_group(A, group, n=1)
        gsB = _attach_group(B, group, n=2)
        A._wire_edge(gsA, B.node_id)
        gsA.peers.add(B.node_id)
        B._wire_edge(gsB, A.node_id)
        gsB.peers.add(A.node_id)

    # Third peer: A has a direct edge to THIRD_PEER in G1 only.
    A._wire_edge(A._groups["G1"], THIRD_PEER)
    A._groups["G1"].peers.add(THIRD_PEER)
    return A, B


def test_init_dm_leaves_group_edges_untouched():
    """The core regression: _init_dm must not mutate any group edge."""
    A, B = _build_pair_with_sibling()

    snapshot = {
        ("G1", "send", THIRD_PEER): A._groups["G1"].send_edges[THIRD_PEER].matrix.get_hash(),
        ("G1", "send", B.node_id):  A._groups["G1"].send_edges[B.node_id].matrix.get_hash(),
        ("G1", "recv", B.node_id):  A._groups["G1"].recv_edges[B.node_id].matrix.get_hash(),
        ("G2", "send", B.node_id):  A._groups["G2"].send_edges[B.node_id].matrix.get_hash(),
        ("G2", "recv", B.node_id):  A._groups["G2"].recv_edges[B.node_id].matrix.get_hash(),
    }

    asyncio.run(A._init_dm(B.node_id))

    assert B.node_id in A._dms, "DM tunnel was not established"

    for (group, direction, peer), before in snapshot.items():
        edges = (A._groups[group].send_edges if direction == "send"
                 else A._groups[group].recv_edges)
        after = edges[peer].matrix.get_hash()
        assert after == before, (
            f"_init_dm mutated the {direction} group edge {group}:{peer} "
            f"(0x{before:x} -> 0x{after:x}) — Spanning-Tree Polarization leaked "
            f"onto a shared group edge (the original desync bug)."
        )


def test_dm_edges_are_oriented_and_symmetric():
    """
    The DM tunnel's own edges ARE polarized, and both endpoints derive the
    identical orientation, so the two copies of each directed edge stay synced.
    """
    A, B = _build_pair_with_sibling()
    asyncio.run(A._init_dm(B.node_id))

    dm_seed, _, _, _, _ = A._derive_dm_seed(B.node_id)
    dmA = A._dms[B.node_id]

    # The receiver builds its side from the same shared seed (delta is irrelevant
    # to orientation, which happens at genesis before any ratchet).
    dmB = B._build_dm_state(A.node_id, dm_seed, 0.0)

    # A's A->B send edge must equal B's A->B recv edge (same directed edge).
    assert dmA.send_edge.matrix.get_hash() == dmB.recv_edge.matrix.get_hash(), (
        "DM A->B edge desynced across endpoints after orientation"
    )
    # A's B->A recv edge must equal B's B->A send edge.
    assert dmA.recv_edge.matrix.get_hash() == dmB.send_edge.matrix.get_hash(), (
        "DM B->A edge desynced across endpoints after orientation"
    )

    # And orientation actually moved the state off genesis (the feature still runs).
    fresh = EdgeCrypto(A.node_id, B.node_id, "dm", dm_seed)
    assert dmA.send_edge.matrix.get_hash() != fresh.matrix.get_hash(), (
        "DM edge was not polarized — orientation did not run"
    )


def test_orientation_symmetry_principle():
    """
    Documents why one-sided orientation is the bug and two-sided identical
    orientation is the fix, at the crypto layer (no gateway involved).
    """
    e_send = EdgeCrypto("X", "Y", "dm", "shared_seed")   # X->Y on sender
    e_recv = EdgeCrypto("X", "Y", "dm", "shared_seed")   # X->Y mirror on receiver
    assert e_send.matrix.get_hash() == e_recv.matrix.get_hash(), "genesis mismatch"

    target = int("a" * 16, 16)

    # One-sided orientation (the old _init_dm behaviour) → desync.
    e_send.orient_toward(target)
    assert e_send.matrix.get_hash() != e_recv.matrix.get_hash(), (
        "one-sided orientation should desync the edge"
    )

    # Both sides orient toward the SAME target (the fix) → resync.
    e_recv.orient_toward(target)
    assert e_send.matrix.get_hash() == e_recv.matrix.get_hash(), (
        "identical two-sided orientation should keep the edge in sync"
    )


def _main() -> int:
    tests = [
        test_init_dm_leaves_group_edges_untouched,
        test_dm_edges_are_oriented_and_symmetric,
        test_orientation_symmetry_principle,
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
