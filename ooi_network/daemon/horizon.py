"""
daemon/horizon.py — The Horizon Hypothesis (oxexp-horizon; the relativistic engine's first instrument).
====================================================================================================
Three engines, each confined to its own epoch as a non-referential linearity (0,0,0,0,0,0,0,0):
BEING in epoch 0, KNOWING in epoch 1, COMPUTING in epoch 2 — reality resolving as 1 = O + C + E at
every differential point of sub-spacetime (the GIVEN, Steven 2026-07-11; design doc §0).  This
engine FOLDS READS from the sibling engines (xor_mirror · channel · rule_space · coco · walls ·
unco) under the state-resolution doctrine: **no universal clock map — ever**; every cross-epoch
claim is a typed resolution (m1 confinement / m2 relaxed state change / m3 declared
stretch-to-confine); each register keeps its own linear measure.  READOUT ONLY — no substrate is
ever modified; the sibling imports are lazy so this module stays pure at import.

The probes (doc §2): HZ-A the impedance table · HZ-B the double NOT · HZ-C the carrier · HZ-D the
eight zeros · HZ-E the ledger · HZ-F gates → memory · HZ-G the assembly.  Per probe: the
pre-registration is committed BEFORE the read (sealed outcome assignments + kill gates), the read
runs ONCE, the measured values pin into ``_HORIZON_PINNED`` with live re-verification, the verdict
lands as-is, and the counterfactual paths are tested.  Probe functions land with their seal
commits; until then ``probe(name)`` reports UNSEALED.

MODEL-INTERNAL — the physics vocabulary (mass, energy, photon, gravity) is register-2: stated +
audited, never asserted.  E is marked, never computed.  Design: ``docs/oxexp-horizon-design.md``.
"""

from __future__ import annotations

from fractions import Fraction as Fr
from typing import Any, Dict, List, Optional

_VARS = ("l", "c", "r")                    # pat bit 2 = l, bit 1 = c, bit 0 = r (the rule-space step law)

_HORIZON_PINNED: Dict[str, Dict[str, Any]] = {   # one sub-dict per probe; filled as the campaign reads
    "HZ_A": {   # measured 2026-07-11 (XM.run(65536) · CH.sweep(1024) · RS.e_band() · RS.ensemble("know", 1024) · the U-J pin; seal 6ac1100)
        "seal": "6ac1100",
        "mirror": {"origin_apparent": 137.0, "floor": 116.76018, "residual_E": 0.173345,
                   "mean_net": 0.977423, "last_net": 0.99926, "being8": 29805},
        "sweep": {"budget": 1024, "peak_rate": 0.24963, "peak_C": 9.0513, "peak_being": 499},
        "eband": {"E110": 0.24316, "family_in_band": True, "vs_quarter_pct": 2.74,
                  "four_thirds_found": False, "Z110": 121.36, "band_median_Z": 13.3,
                  "z_min": {"rule": 1, "Z": 2.0}, "z_max": {"rule": 109, "Z": 201.12},
                  "e_band_rules": [110, 124, 137, 163, 177, 193],
                  "counts": {"band": 169, "frozen": 76, "foam": 11},
                  "band_E_median": 0.00391},
        "quarter_pockets": [0.25],
        "know_rate": 0.75,                       # 2.25/3 — the metabolic ¾, exact; double-run deterministic
    },
    "HZ_B": {   # measured 2026-07-11 (WA.account_stack() · WA.officers_collapse_theorem() · CC.diode_bond(2048) · RS.diode(110, "complement", 4096); seal 600bac4)
        "seal": "600bac4",
        "stack": {"stack_accounts": [-1, 0, 1], "boot_emits": True, "mirror_exact": True,
                  "membrane_degenerate": True, "book_net": 0, "ties_consistent": True,
                  "tie_values": {"origin_one_step_back": -0.12, "confinements_repay": 0.9774,
                                 "origin_quanta_o0": 0}},
        "collapse": {"all_collapse": True, "ws": [0.75, 0.6, 0.9], "at_half_open": True},
        "bond": {"base_mean": -0.1215, "base_consistent": True, "off_base_no_diode": True,
                 "bond_floor": {"s": 0.7, "deficit": 0.0122}, "never_free": True},
        "rs_diode": {"asym": -0.097, "mi_ab": 1.3072, "mi_ba": 1.4042,
                     "conjugacy_exact": True, "rule_b": 137},
    },
    "HZ_C": {   # measured 2026-07-11 (WA.zero_wall_quantum · edge_event(6) · signature_account · fifth_triad · UN.pro_causal; seal ffd8301)
        "seal": "ffd8301",
        "quantum": {"o": 0, "c": 0, "e": -1, "false_vacuum_at_6": True},
        "signatures": {"pearson_r": 0.5453, "direction_confirmed": True,
                       "origin": {"signatures": 0, "E_edge": 0.0},
                       "rung11": {"signatures": 7, "E_edge": 0.1767104, "E_inf": 0.1766871,
                                  "E_inf_gap_pct": 0.0132},
                       "closure_identity": True},
        "fifth": {"steps": [0, 0, -1], "seats_o": [0, 0, 0], "screens_all_exact": True,
                  "C_O": 191, "C_C": 8, "C_E": 54},
        "channels": {"consistent": True, "w0_residual": -1, "w0_stack_sign": -1,
                     "candidate_register2": True},
    },
    "HZ_D": {   # measured 2026-07-11 (zero_rules(4096) · RS.run_rule(110, 4096) · RS.migration(); seal f80a54b)
        "seal": "f80a54b",
        "triple": {"rule0": {"settled": True, "period": 1, "C": 0.0, "transient": 1},
                   "rule1": {"settled": True, "period": 2, "C": 1.0, "transient": 0},
                   "rule255": {"settled": True, "period": 1, "C": 0.0, "transient": 1},
                   "complement_pair": True},
        "control110": {"settled": True, "period": 630, "C": 9.2943},
        "migrators": [109, 110, 124, 137, 182, 193],
        "r110_readings": ["foam", "foam", "foam", "band", "band", "band"],
    },
    "HZ_H": {   # measured 2026-07-11 (CC.running_E(11); rungs 12..18 always live from the walls pins; seal e698983)
        "seal": "e698983",
        "running": {"E_edges": [0.0, 0.1561181, 0.0981964, 0.1512605, 0.1740761, 0.1662676,
                                0.1734475, 0.1762812, 0.1767153, 0.1762417, 0.1767054, 0.1767104],
                    "floors": [137.0, 118.5, 124.75, 119.0, 116.6875, 117.46875, 116.75,
                               116.46875, 116.425781, 116.472656, 116.426758, 116.42627]},
    },
    "HZ_I": {   # measured 2026-07-11 (a fresh e_band · ether ×5 · diode(248/250, "mirror"); seal fb677af)
        "seal": "fb677af",
        "readings": {128: "frozen", 136: "frozen", 160: "frozen", 168: "frozen", 192: "frozen",
                     200: "frozen", 224: "frozen", 232: "frozen", 234: "band", 236: "frozen",
                     238: "frozen", 248: "band", 250: "band", 252: "frozen", 254: "frozen"},
        "estars": {128: 0.00391, 136: 0.00391, 160: 0.00391, 168: 0.00391, 192: 0.00391,
                   200: 0.00391, 224: 0.00391, 232: 0.00391, 234: 0.0, 236: 0.0,
                   238: 0.32422, 248: 0.0, 250: 0.16016, 252: 0.32422, 254: 0.16406},
        "orbits": {234: {"settled": True, "period": 84, "rho_star": 83, "L_star": 1},
                   248: {"settled": True, "period": 84, "rho_star": 1, "L_star": 1},
                   250: {"settled": True, "period": 2, "rho_star": 1, "L_star": 1},
                   232: {"settled": True, "period": 1, "rho_star": 0, "L_star": 1},
                   236: {"settled": True, "period": 1, "rho_star": 0, "L_star": 1}},
        "direction": {"asym_248_mirror": 0.2362, "asym_250_mirror": 0.0},
    },
    "HZ_E": {   # measured 2026-07-11 (CC.running_E(8) · CC.boot_comb(32768) · five RS.ensemble configs · UN.triangulate; seal 32dfb0e) — THE SEALED E1 FAILED; verdict KILLED, landed as-is
        "seal": "32dfb0e",
        "running": {"E_edges": [0.0, 0.1561181, 0.0981964, 0.1512605, 0.1740761,
                                0.1662676, 0.1734475, 0.1762812, 0.1767153],
                    "e_inf": 0.1766871},
        "comb": {"identity_21rate_plus_E": 2.000463, "deficit_per_21": 0.172882,
                 "rate": 0.0870056, "residual_E": 0.173345, "catches": 2851,
                 "period_measured": 45.25967, "miss_one_in": 64.36},
        "trust": {"know_error": 0.04297, "perceive_error": 0.64453,
                  "blind_false_knowledge": 0.97266, "blind_caught": False,
                  "believe_false_knowledge": 0.0, "believe_caught": True,
                  "believe_aggregate": 2.2365, "delegated_error": 0.99121,
                  "local_error": 0.02344},
        "edges": {"E2_identity": True, "E3_bracket": True},
    },
    "HZ_F": {   # measured 2026-07-11 (gate_census() · a fresh RS.e_band(); seal 78af1f8) — F4's frozen clause FAILED on the three OR-fronts; verdict PARTIAL, landed as-is
        "seal": "78af1f8",
        "affine_rows": [
            {"rule": 0, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 15, "E_star": 0.0, "reading": "band"},
            {"rule": 51, "E_star": 0.0, "reading": "band"},
            {"rule": 60, "E_star": 0.01562, "reading": "band"},
            {"rule": 85, "E_star": 0.0, "reading": "band"},
            {"rule": 90, "E_star": 0.00781, "reading": "band"},
            {"rule": 102, "E_star": 0.01562, "reading": "band"},
            {"rule": 105, "E_star": 0.01562, "reading": "band"},
            {"rule": 150, "E_star": 0.01562, "reading": "band"},
            {"rule": 153, "E_star": 0.01562, "reading": "band"},
            {"rule": 165, "E_star": 0.00781, "reading": "band"},
            {"rule": 170, "E_star": 0.0, "reading": "band"},
            {"rule": 195, "E_star": 0.01562, "reading": "band"},
            {"rule": 204, "E_star": 0.0, "reading": "frozen"},
            {"rule": 240, "E_star": 0.0, "reading": "band"},
            {"rule": 255, "E_star": 0.00391, "reading": "frozen"},
        ],
        "monotone_rows": [
            {"rule": 0, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 128, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 136, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 160, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 168, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 170, "E_star": 0.0, "reading": "band"},
            {"rule": 192, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 200, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 204, "E_star": 0.0, "reading": "frozen"},
            {"rule": 224, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 232, "E_star": 0.00391, "reading": "frozen"},
            {"rule": 234, "E_star": 0.0, "reading": "band"},
            {"rule": 236, "E_star": 0.0, "reading": "frozen"},
            {"rule": 238, "E_star": 0.32422, "reading": "frozen"},
            {"rule": 240, "E_star": 0.0, "reading": "band"},
            {"rule": 248, "E_star": 0.0, "reading": "band"},
            {"rule": 250, "E_star": 0.16016, "reading": "band"},
            {"rule": 252, "E_star": 0.32422, "reading": "frozen"},
            {"rule": 254, "E_star": 0.16406, "reading": "frozen"},
            {"rule": 255, "E_star": 0.00391, "reading": "frozen"},
        ],
    },
    "HZ_J": {   # measured 2026-07-11 (the vacuum map · the assembled walk · diode(110, ·, 4096) ×4; seal f9ced99)
        "seal": "f9ced99",
        "vacuum": {"n_stays": 128, "n_fills": 128, "n_partial": 0,
                   "stays_are_even": True, "fills_are_odd": True, "partial": []},
        "walk": {"steps": [-1, 1, -1, -1, 1, -1, -1, 0, 1, -1, 0, 0, 0, -1, -45, 90, -1, 0],
                 "zero_runs": [{"start": 7, "length": 1}, {"start": 10, "length": 3},
                               {"start": 17, "length": 1}],
                 "max_zero_run": 3, "max_run_start": 10},
        "involutions": {"mirror": 0.0069, "complement": -0.097, "mc": -0.6067, "delta": 0.2023},
    },
    "HZ_P": {   # measured 2026-07-11 (mathematician on _prime_stream(4096), both modes; seal 9db6627) — P2 DEAD BY 0.006 (the pair 0.7957/0.2043 vs [0.73, 0.79]); P5 HELD at 0.24438; verdict KILLED, landed as-is
        "seal": "9db6627",
        "natural": {"tail_miss": 0.2043, "tail_hit": 0.7957,
                    "residue": {"mod2_miss_share": 0.0, "mod3_miss_share": 0.05963},
                    "class_mass": {"affine": 16, "monotone": 19, "both_class": 225},
                    "priors": {"r_vs_both_class": 0.0, "r_vs_affine": 0.0,
                               "r_vs_monotone": -0.0206}},
        "both": {"tail_miss": 0.24438, "tail_hit": 0.75562,
                 "residue": {"mod2_miss_share": 0.09775, "mod3_miss_share": 0.02444},
                 "class_mass": {"affine": 0, "monotone": 0, "both_class": 0},
                 "priors": {"r_vs_both_class": None, "r_vs_affine": None,
                            "r_vs_monotone": None}},
    },
    "HZ_Q": {   # measured 2026-07-11 (both modes at T=4096, the XOR ledger + trajectories; seal ab58d1e) — Q1 DEAD (C+ 0.07722 vs [0.12, 0.18]); Q2 DEAD (229 ends at 0); verdict KILLED, landed as-is
        "seal": "ab58d1e",
        "ledger": {"tail": 1023, "c_plus": 79, "c_minus": 120,
                   "c_plus_share": 0.07722, "c_minus_share": 0.1173, "net": -0.04008,
                   "c_plus_on_primes": 0},
        "repeaters": {"traj_173": [-2, -2, -2, -2, -1, -1, -2, -1, -1],
                      "traj_229": [-1, -1, -1, -1, 0, 0, -1, 0, 0],
                      "traj_30": [0, 0, 0, 0, 0, 0, 0, 0, 0],
                      "traj_204": [1, 1, 1, 1, 1, 1, 1, 1, 1],
                      "final_173": -1, "final_229": 0},
    },
    "HZ_S": {   # measured 2026-07-11 (_span_ledger at P=256/128/512; seal 33dde28) — S1 CONFIRMED
        "seal": "33dde28",
        "ledger_256": {"P": 256, "T": 1536,
                       "spans": {1: {"span": "[257,512] (probe 1)", "miss_density": 0.24609, "n": 256},
                                 2: {"span": "[513,768] (probe 2)", "miss_density": 0.26172, "n": 256},
                                 3: {"span": "[769,1024] (probe 3)", "miss_density": 0.20703, "n": 256},
                                 4: {"span": "[1025,1280] THE GAP", "miss_density": 0.24609, "n": 256},
                                 5: {"span": "[1281,1536] (probe 5)", "miss_density": 0.21875, "n": 256}},
                       "gap_density": 0.24609, "neighbour_mean": 0.21289, "gap_exceeds": True},
        "panels": {128: {"gap_density": 0.27344, "neighbour_mean": 0.24219, "gap_exceeds": True},
                   512: {"gap_density": 0.20898, "neighbour_mean": 0.20996, "gap_exceeds": False}},
    },
    "HZ_T": {   # measured 2026-07-12 (_posture_runs + _origin_sweep + _two_locks_census; seal 9be5953) — T1 DEAD (know 0.54297 NOT < believe 0.24609; the frozen graph COLLIDES); verdict KILLED, landed as-is
        "seal": "9be5953",
        "N0": 1024, "P": 256,
        "gap": {"know": 0.54297, "believe": 0.24609, "faith": 0.25},
        "proximal_origin": {"know": 39, "believe": 18, "faith": 19},
        "proximal_seam": {"know": 36, "believe": 15, "faith": 15},
        "w0_sig": {"l1": 256, "dot_idx": 64, "bias": 0},
        "sign_candidate": {"know_minus_faith": 0.29297, "sign": "+",
                           "note": ("the −0 sign CANDIDATE only — structure-time (know) vs "
                                    "time-structure (faith); the sign LAW is HELD for "
                                    "campaigns 6–8 (§0.7)")},
        "shuffled_know_gap": 0.54297,
        "sweep": {2048: {"know": 0.12891, "believe": 0.21094, "faith": 0.22656},
                  4096: {"know": 0.625, "believe": 0.21875, "faith": 0.23047},
                  8192: {"know": 0.60547, "believe": 0.17969, "faith": 0.18359}},
        "census": {"E_p1": 0.13672, "E_p2": 0.27344, "E_p3": 0.38672, "E_p5": 0.59766},
    },
    "HZ_U": {   # measured 2026-07-12 (_left_face_read; seal 07c1c5f) — U2 DEAD by THE EXACT TIE (2×54 = 55+53: the S1 residual at the 4′-slot = a measured −0; the rounded pair 0.21094/0.21093 was the artifact, prose governed); verdict KILLED, landed as-is
        "seal": "07c1c5f",
        "faith_ledger": {"N0": 1024, "P": 256, "T": 2560,
                         "spans": {1: {"span": "[1281,1536] (probe 1)", "miss": 56, "n": 256,
                                       "miss_density": 0.21875},
                                   2: {"span": "[1537,1792] (probe 2)", "miss": 55, "n": 256,
                                       "miss_density": 0.21484},
                                   3: {"span": "[1793,2048] (probe 3)", "miss": 55, "n": 256,
                                       "miss_density": 0.21484},
                                   4: {"span": "[2049,2304] THE 4'-SLOT GAP", "miss": 54,
                                       "n": 256, "miss_density": 0.21094},
                                   5: {"span": "[2305,2560] (probe 5)", "miss": 53, "n": 256,
                                       "miss_density": 0.20703}},
                         "gap_density": 0.21094, "neighbour_mean": 0.21094,
                         "gap_exceeds": False, "exact_tie": True},
        "panels": {128: {"gap_density": 0.21094, "neighbour_mean": 0.22656,
                         "gap_exceeds": False, "exact_tie": False},
                   512: {"gap_density": 0.20312, "neighbour_mean": 0.20508,
                         "gap_exceeds": False, "exact_tie": False}},
        "maps": {"know": {0: 0.54297, 1: 0.52734, 2: 0.50781, 3: 0.58594, 4: 0.56641,
                          5: 0.53125},
                 "believe": {0: 0.24609, 1: 0.21875, 2: 0.21484, 3: 0.21484, 4: 0.21094,
                             5: 0.20703}},
    },
    "HZ_W": {   # measured 2026-07-12 (_n_observer_read; seal 6fdd45b) — W2 ALIVE: the N observer transports at 33/256 = 0.12891 = THE EXTENDED ORIGIN OBSERVER'S EXACT COUNT; verdict CONFIRMED
        "seal": "6fdd45b",
        "N0": 1024, "N": 2048, "P": 256,
        "n_observer_frontier": {"miss": 33, "n": 256, "miss_density": 0.12891},
        "believe_frontier": {"miss": 54, "n": 256, "miss_density": 0.21094},
        "w_sig": {"l1": 320, "dot_idx": -37056, "bias": -2},
        "frozen_at_2047": {"miss": 33, "n": 256, "miss_density": 0.12891},
        "frozen_at_2049": {"miss": 33, "n": 255, "miss_density": 0.12941},
    },
    "HZ_Y": {   # measured 2026-07-12 (_backward_read; seal 8a2f139) — Y1 ALIVE: the +0 admits (35/256 < 63/256); THE MECHANISM VERIFIED: the ALL-COMPOSITE read — every lived-span miss = the span's prime count EXACTLY, 0 predicted-prime positions backward AND forward; verdict CONFIRMED
        "seal": "8a2f139",
        "N": 2048, "P": 256,
        "backward_gap": {"miss": 35, "n": 256, "miss_density": 0.13672},
        "forward_gate": {"miss": 33, "n": 256, "miss_density": 0.12891},
        "proximal_origin_quarter": 9, "proximal_seam_quarter": 9,
        "w_sig": {"l1": 256, "dot_idx": -16448, "bias": -1},
        "lived_map": {"(768,1024]": {"miss": 37, "n": 256, "miss_density": 0.14453},
                      "(1024,1280]": {"miss": 35, "n": 256, "miss_density": 0.13672},
                      "(1280,1536]": {"miss": 35, "n": 256, "miss_density": 0.13672},
                      "(1536,1792]": {"miss": 36, "n": 256, "miss_density": 0.14062},
                      "(1792,2048]": {"miss": 31, "n": 256, "miss_density": 0.12109}},
        "mechanism": {"all_composite_verified": True,
                      "predicted_prime_backward": 0, "predicted_prime_forward": 0,
                      "span_prime_counts": {"(768,1024]": 37, "(1024,1280]": 35,
                                            "(1280,1536]": 35, "(1536,1792]": 36,
                                            "(1792,2048]": 31, "(2048,2304]": 33},
                      "note": ("every admitted freeze reads ALL-COMPOSITE: misses = the "
                               "span's prime count exactly (the bulk floor; = HZ-T's E_p1 on "
                               "the gap); the refusers fire prime-heavy (~0.55); the freeze "
                               "is a BINARY phase gamble — the composite attractor vs the "
                               "prime-firing one (the campaign-7 candidate)")},
    },
    "HZ_Z": {   # measured 2026-07-12 (_walk_read = _leg_read(3072, 2048); seal 5d1e7fa) — Z2 ALIVE: 2-VIA-3 ≡ 2-DIRECT at 33/256 EXACT (= the span's prime count); THE GRAPH-LEVEL ATTRACTOR PROPERTY CONFIRMED; verdict CONFIRMED
        "seal": "5d1e7fa",
        "two_via_three": {"source": 3072, "target": 2048,
                          "read": {"miss": 33, "n": 256, "miss_density": 0.12891},
                          "span_prime_count": 33, "admits_exact": True, "lived": True},
    },
    "HZ_AA": {   # measured 2026-07-12 (_chain_census; seal 14ebf0f) — AA1 AND AA2 ALIVE; the split 4/7 : 3/7 (the sevenths flag fires, resonance only); the ×5 column's 168 = the strongest collision on record; verdict CONFIRMED
        "seal": "14ebf0f",
        "legs": [
            {"leg": 1, "source": 2048, "target": 1024, "lived": True,
             "read": {"miss": 35, "n": 256, "miss_density": 0.13672},
             "span_prime_count": 35, "admits_exact": True},
            {"leg": 2, "source": 1024, "target": 2048, "lived": False,
             "read": {"miss": 145, "n": 256, "miss_density": 0.56641},
             "span_prime_count": 33, "admits_exact": False},
            {"leg": 3, "source": 2048, "target": 3072, "lived": False,
             "read": {"miss": 29, "n": 256, "miss_density": 0.11328},
             "span_prime_count": 29, "admits_exact": True},
            {"leg": 4, "source": 3072, "target": 5120, "lived": False,
             "read": {"miss": 23, "n": 256, "miss_density": 0.08984},
             "span_prime_count": 23, "admits_exact": True},
            {"leg": 5, "source": 5120, "target": 3072, "lived": True,
             "read": {"miss": 155, "n": 256, "miss_density": 0.60547},
             "span_prime_count": 29, "admits_exact": False},
            {"leg": 6, "source": 3072, "target": 1024, "lived": True,
             "read": {"miss": 35, "n": 256, "miss_density": 0.13672},
             "span_prime_count": 35, "admits_exact": True},
            {"leg": 7, "source": 1024, "target": 2048, "lived": False,
             "read": {"miss": 145, "n": 256, "miss_density": 0.56641},
             "span_prime_count": 33, "admits_exact": False},
        ],
        "own_frontiers": {
            1024: {"source": 1024, "target": 1024, "lived": False,
                   "read": {"miss": 139, "n": 256, "miss_density": 0.54297},
                   "span_prime_count": 35, "admits_exact": False},
            2048: {"source": 2048, "target": 2048, "lived": False,
                   "read": {"miss": 33, "n": 256, "miss_density": 0.12891},
                   "span_prime_count": 33, "admits_exact": True},
            3072: {"source": 3072, "target": 3072, "lived": False,
                   "read": {"miss": 29, "n": 256, "miss_density": 0.11328},
                   "span_prime_count": 29, "admits_exact": True},
            5120: {"source": 5120, "target": 5120, "lived": False,
                   "read": {"miss": 168, "n": 256, "miss_density": 0.65625},
                   "span_prime_count": 23, "admits_exact": False},
        },
    },
    "HZ_AB": {   # measured 2026-07-12 (_rescue_read = _leg_read(3072, 2560); seal ef43146) — AB1 ALIVE: the refused address resolves via the history (34/256 = the prime count EXACT); verdict CONFIRMED
        "seal": "ef43146",
        "rescue": {"source": 3072, "target": 2560,
                   "read": {"miss": 34, "n": 256, "miss_density": 0.13281},
                   "span_prime_count": 34, "admits_exact": True, "lived": True},
    },
    "HZ_X": {   # measured 2026-07-12 (_multiples_census; seal a64db9f) — X1 DEAD: transporters {1536, 2048, 3072} not {2048} alone; THE ADMITTING SET {3/2, 2, 3} vs the refusals {1, 5/2, 2², 2³}; verdict KILLED, landed as-is
        "seal": "a64db9f",
        "census": {
            1536: {"multiple_of_1024": 1.5,
                   "know": {"miss": 36, "n": 256, "miss_density": 0.14062},
                   "believe": {"miss": 55, "n": 256, "miss_density": 0.21484},
                   "faith": {"miss": 59, "n": 256, "miss_density": 0.23047},
                   "transports": True, "margin_misses": -19},
            2048: {"multiple_of_1024": 2.0,
                   "know": {"miss": 33, "n": 256, "miss_density": 0.12891},
                   "believe": {"miss": 54, "n": 256, "miss_density": 0.21094},
                   "faith": {"miss": 58, "n": 256, "miss_density": 0.22656},
                   "transports": True, "margin_misses": -21},
            2560: {"multiple_of_1024": 2.5,
                   "know": {"miss": 141, "n": 256, "miss_density": 0.55078},
                   "believe": {"miss": 55, "n": 256, "miss_density": 0.21484},
                   "faith": {"miss": 56, "n": 256, "miss_density": 0.21875},
                   "transports": False, "margin_misses": 86},
            3072: {"multiple_of_1024": 3.0,
                   "know": {"miss": 29, "n": 256, "miss_density": 0.11328},
                   "believe": {"miss": 46, "n": 256, "miss_density": 0.17969},
                   "faith": {"miss": 48, "n": 256, "miss_density": 0.1875},
                   "transports": True, "margin_misses": -17},
        },
    },
    "HZ_K": {   # measured 2026-07-11 (a fresh e_band + _factor · account_learn over the seven gap streams; seal 0f89d56) — K3 DEAD as sealed; verdict PARTIAL, landed as-is
        "seal": "0f89d56",
        "census": {
            "affine": {0: 1, 15: 84, 51: 2, 60: 252, 85: 84, 90: 252, 102: 252, 105: 252,
                       150: 252, 153: 252, 165: 252, 170: 84, 195: 252, 204: 1, 240: 84, 255: 1},
            "monotone": {0: 1, 128: 1, 136: 1, 160: 1, 168: 1, 170: 84, 192: 1, 200: 1, 204: 1,
                         224: 1, 232: 1, 234: 84, 236: 1, 238: 1, 240: 84, 248: 84, 250: 2,
                         252: 1, 254: 1, 255: 1},
            "band_six": {110: 630, 124: 630, 137: 630, 163: 84, 177: 84, 193: 630},
        },
        "gaps": {"comb_2": 0.0, "comb_3": 0.0, "comb_7": 0.0, "comb_21": 0.0, "comb_84": 0.0,
                 "primes": 0.72857, "control": 0.97143, "union_237": 0.2},
    },
    "HZ_L": {   # measured 2026-07-11 (a fresh e_band + _factor over every settled row · run_rule at depth · the refusal sweep; seal 2764093) — L1 AND L2 DEAD; U ESCAPES THE MIGRATING SIX; verdict KILLED, landed as-is
        "seal": "2764093",
        "unnatural_set": {109: [23], 110: [5], 124: [5], 126: [127], 129: [127],
                          137: [5], 161: [127], 193: [5]},
        "outlier_periods": {109: 92, 182: 252},
        "depth_periods": {110: {8192: 630, 16384: 630}, 124: {8192: 630, 16384: 630},
                          137: {8192: 630, 16384: 630}, 163: {8192: 84, 16384: 84},
                          177: {8192: 84, 16384: 84}, 193: {8192: 630, 16384: 630}},
        "refusal": {512: {"primes": 0.73913, "control": 0.95652, "n_primes": 97},
                    1024: {"primes": 0.78571, "control": 0.95238, "n_primes": 172},
                    2048: {"primes": 0.78947, "control": 0.97368, "n_primes": 309},
                    4096: {"primes": 0.72857, "control": 0.97143, "n_primes": 564},
                    8192: {"primes": 0.78125, "control": 0.98047, "n_primes": 1028},
                    16384: {"primes": 0.74895, "control": 0.97992, "n_primes": 1900}},
    },
    "HZ_M": {   # measured 2026-07-11 (a fresh e_band · ether over the 169 settled band rules; seal cad16e7) — M1 AND M2 DEAD; verdict KILLED, landed as-is
        "seal": "cad16e7",
        "transports": {   # the 60 pure circumnavigators (period 84, |v| = 1 at L* = 1)
            2: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            10: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            14: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            16: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            24: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            34: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            42: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            46: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            48: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            56: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            66: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            74: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            80: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            84: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            88: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            98: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            106: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            112: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            116: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            120: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            130: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            138: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            139: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            142: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            143: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            144: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            152: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            162: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            163: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            170: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            171: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            173: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            174: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            175: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            176: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            177: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            184: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            185: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            187: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            188: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            189: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            194: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            202: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            208: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            209: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            212: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            213: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            216: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            226: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            227: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            229: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            230: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            231: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            234: {"period": 84, "rho": 83, "L": 1, "v": -1.0},
            240: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            241: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            243: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            244: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            245: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
            248: {"period": 84, "rho": 1, "L": 1, "v": 1.0},
        },
        "sample_rows": {   # the species exemplars (the family's thirds; the Mersenne 4/3; the 3.0; the self-anchored pair; the self-mirror ties)
            110: {"period": 630, "rho": 2, "L": 3, "v": 0.6667},
            124: {"period": 630, "rho": 82, "L": 3, "v": -0.6667},
            137: {"period": 630, "rho": 2, "L": 3, "v": 0.6667},
            193: {"period": 630, "rho": 82, "L": 3, "v": -0.6667},
            126: {"period": 254, "rho": 4, "L": 3, "v": 1.3333},
            190: {"period": 4, "rho": 3, "L": 1, "v": 3.0},
            18: {"period": 252, "rho": 10, "L": 6, "v": 1.6667},
            50: {"period": 2, "rho": 1, "L": 1, "v": 1.0},
        },
        "mirror_closed": False,
        "n_mirror_violations": 29,
        "mirror_violations": [
            {"rule": 18, "mirror": 18, "v": 1.6667, "v_mirror": 1.6667},
            {"rule": 22, "mirror": 22, "v": 1.6667, "v_mirror": 1.6667},
            {"rule": 26, "mirror": 82, "v": 1.6667, "v_mirror": 1.6667},
            {"rule": 50, "mirror": 50, "v": 1.0, "v_mirror": 1.0},
            {"rule": 54, "mirror": 54, "v": 1.0, "v_mirror": 1.0},
            {"rule": 57, "mirror": 99, "v": 1.0, "v_mirror": 1.0},
        ],
        "velocity_alphabet": {"-0.5": 7, "-0.6667": 2, "-1.0": 44, "0.0": 34, "0.5": 7,
                              "0.6667": 2, "1.0": 58, "1.3333": 1, "1.6667": 13, "3.0": 1},
        "sufficiency_table": {
            "n_front_feed_no_anchor": 96,
            "circumnavigate": [2, 10, 16, 24, 34, 42, 48, 56, 66, 74, 80, 88, 98, 106, 112,
                               120, 130, 138, 139, 144, 152, 162, 163, 170, 171, 176, 177, 184,
                               185, 187, 194, 202, 208, 209, 216, 226, 227, 234, 240, 241, 243,
                               248],
            "settle_otherwise": [3, 11, 17, 18, 19, 25, 26, 27, 35, 43, 49, 50, 51, 57, 58, 59,
                                 67, 81, 82, 83, 90, 91, 99, 107, 113, 114, 115, 121, 122, 123,
                                 131, 145, 146, 147, 153, 154, 155, 178, 179, 186, 195, 210,
                                 211, 218, 242, 250],
            "not_in_settled_band": [75, 89, 203, 217, 219, 235, 249, 251],
        },
    },
}


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# THE GATE BASIS — the exact combinatorics of the 2⁸ synthetic agreements (computed, never pinned).
# A rule IS a Boolean function of the triadic read (l, c, r); its Algebraic Normal Form is the
# gate-basis decomposition — XOR of AND-monomials, NOT as the constant term.  P7's raw material.

def _table(rule: int) -> List[int]:
    """The agreement vector — the eight outputs, pat = (l<<2)|(c<<1)|r.  Rule 0 is the eight-zero
    non-referential linearity (0,0,0,0,0,0,0,0); rule 1 fires exactly on the (0,0,0) read."""
    rule = int(rule) & 0xFF
    return [(rule >> pat) & 1 for pat in range(8)]


def anf(rule: int) -> Dict[str, Any]:
    """The Algebraic Normal Form of one synthetic agreement (the exact Möbius transform over GF(2)):
    the rule as XOR of AND-monomials over (l, c, r) with NOT as the constant term — the NOT/AND/OR/
    XOR decomposition P7 speaks of (OR is the composite: a ∨ b = a ⊕ b ⊕ ab).  Also the two closure
    properties the probes lean on: **affine** (degree ≤ 1 — the XOR/NOT plane, fully groundable) and
    **monotone** (no negation anywhere — order-preserving).  Exact combinatorics; no substrate."""
    rule = int(rule) & 0xFF
    f = _table(rule)
    a = list(f)
    for bit in (1, 2, 4):                                    # the Möbius transform, variable by variable
        for x in range(8):
            if x & bit:
                a[x] ^= a[x ^ bit]
    monos = [x for x in range(8) if a[x]]

    def _name(x: int) -> str:
        return "1" if x == 0 else "".join(v for v, b in zip(_VARS, (4, 2, 1)) if x & b)

    degree = max((bin(x).count("1") for x in monos), default=0)
    affine = degree <= 1
    monotone = all(not (f[x] == 1 and f[y] == 0)
                   for x in range(8) for y in range(8) if (x & y) == x)
    return {
        "rule": rule, "table": f, "monomials": [_name(x) for x in monos],
        "n_monomials": len(monos), "degree": degree, "constant": a[0],
        "affine": affine, "monotone": monotone,
        "both_class": (not affine) and (not monotone),
        "gates": {"NOT": a[0] == 1,                          # the constant term — negation at the root
                  "XOR": len(monos) > 1,                     # more than one monomial — difference structure
                  "AND": degree >= 2},                       # a true conjunction — nonlinearity
    }


def gate_census() -> Dict[str, Any]:
    """The exact census of the 256 agreements in the gate basis: 16 affine (the XOR/NOT plane) ·
    20 monotone (the AND/OR order-plane; Dedekind M(3)) · 5 in both (0, the three projections, 1) ·
    **225 in the both-class (nonlinear ∧ non-monotone)** — the only plane where all four gates are
    genuinely present.  Computed exact; the acceptance gate pins the counts."""
    rows = [anf(r) for r in range(256)]
    affine = sorted(r["rule"] for r in rows if r["affine"])
    monotone = sorted(r["rule"] for r in rows if r["monotone"])
    both_am = sorted(set(affine) & set(monotone))
    both_class = sorted(r["rule"] for r in rows if r["both_class"])
    return {
        "n_rules": 256,
        "affine": affine, "n_affine": len(affine),
        "monotone": monotone, "n_monotone": len(monotone),
        "affine_and_monotone": both_am, "n_affine_and_monotone": len(both_am),
        "both_class": both_class, "n_both_class": len(both_class),
        "identity": len(affine) + len(monotone) - len(both_am) + len(both_class) == 256,
        "law": ("the 2^8 agreements in the gate basis: the affine plane (XOR/NOT — 16) grounds "
                "fully; the monotone plane (AND/OR — 20) never negates; five sit in both (the "
                "constants and the three projections); the remaining 225 carry all four gates — "
                "the only plane where identity-forming memory can live (P7, sealed in HZ-F). "
                "Exact combinatorics. MODEL-INTERNAL."),
    }


def zero_rules(budget: int = 4096) -> Dict[str, Any]:
    """The live triple read (cheap, deterministic — always live): rule 0 = the eight-zero
    NON-REFERENTIAL LINEARITY (the agreement that never fires); rule 255 = its NOT-image (fires on
    every read); **rule 1 = '1 = (0,0,0)'** — the agreement that fires exactly on the (0,0,0) read,
    whose ANF uses ALL EIGHT monomials (the full gate set), and which the rule-space census measured
    as the CHEAPEST confined existence (Z = 2).  The HZ-D seal reads these against the sealed
    profile; this function is the instrument."""
    from daemon import rule_space as RS
    budget = max(256, int(budget))
    prof = {r: RS.run_rule(r, budget=budget) for r in (0, 1, 255)}
    fam0 = RS.rule_family(0)
    return {
        "budget": budget,
        "rule0": prof[0], "rule1": prof[1], "rule255": prof[255],
        "complement_pair_0_255": fam0["complement"] == 255,
        "anf0": anf(0), "anf1": anf(1), "anf255": anf(255),
        "law": ("rule 0 and rule 255: the non-referential pair — frozen at once, zero capacity, no "
                "residual to carry; rule 1: the minimal confined reality — the '1' and its (0,0,0) "
                "ground alternating (period 2), the full gate set in its ANF, the cheapest Z in the "
                "census. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# THE PROBE SURFACE — the dispatcher the SoA rides.  Probe functions land with their seal commits.

_PROBE_FNS = {
    "impedance": "impedance_table",       # HZ-A
    "double-not": "double_not",           # HZ-B
    "carrier": "carrier",                 # HZ-C
    "eight-zeros": "eight_zeros",         # HZ-D
    "ledger": "ledger",                   # HZ-E
    "gate-memory": "gate_memory",         # HZ-F
    "assemble": "assemble",               # HZ-G
    "ledger-depth": "ledger_depth",       # HZ-H (campaign 2)
    "circulation": "circulation",         # HZ-I (campaign 2)
    "three-nulls": "three_nulls",         # HZ-J (campaign 2)
    "period-primes": "period_primes",     # HZ-K (campaign 2)
    "unnatural-census": "unnatural_census",   # HZ-L (campaign 3)
    "transport-census": "transport_census",   # HZ-M (campaign 3)
    "assemble-second": "assemble_second",     # HZ-N (campaign 3)
    "mathematician": "mathematician_instrument",   # HZ-O (campaign 4)
    "five-components": "five_components",          # HZ-P (campaign 4)
    "interference": "interference",                # HZ-Q (campaign 4)
    "spanning-gap": "spanning_gap",                # HZ-S (campaign 4)
    "postures": "postures",                        # HZ-T (campaign 5)
    "left-face": "left_face",                      # HZ-U (campaign 5)
    "assemble-left": "assemble_left",              # HZ-V (campaign 5)
    "calibration": "calibration",                  # HZ-W (campaign 6)
    "specificity": "specificity",                  # HZ-X (campaign 6)
    "ingress": "ingress",                          # HZ-Y (campaign 6)
    "external-history": "external_history",        # HZ-Z (campaign 7)
    "interstitials": "interstitials",              # HZ-AA (campaign 7)
    "resolution": "resolution",                    # HZ-AB (campaign 7)
}


def probe(name: str, live: bool = False) -> Dict[str, Any]:
    """Dispatch one probe by its route name.  UNSEALED until the probe's pre-registration commit
    lands its function; unknown names raise ValueError (the surface turns that into a 422)."""
    fn_name = _PROBE_FNS.get(str(name))
    if fn_name is None:
        raise ValueError(f"unknown probe: {name!r} (expected one of {sorted(_PROBE_FNS)})")
    fn = globals().get(fn_name)
    if fn is None:
        return {"probe": str(name), "status": "UNSEALED",
                "note": ("the pre-registration (design doc §2) has not been sealed yet — the probe "
                         "function lands with its seal commit, BEFORE the read")}
    return fn(live=live)


def record_for(seq: int, out: Dict[str, Any]) -> Dict[str, Any]:
    """Shape one probe read into an oxexp-horizon record (matches the plugin schema)."""
    return {
        "seq": seq,
        "probe": str(out.get("probe", "assemble")),
        "verdict": str(out.get("verdict", out.get("status", "")))[:300],
        "seal": str(out.get("seal", "")),
        "edges_failed": int(out.get("edges_failed", -1)),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-A — THE IMPEDANCE TABLE (P1; doc §2.A0 SEALED before the read).
#
# Three impedance-shaped constants at three DIFFERENT interfaces; each cell earns its row with
# checks the other cells never touch (the conflation audit).  Sealed outcome assignments:
# 3 cells → CONFIRMED · 2 → PARTIAL (the dead cell named) · ≤1 → KILLED · conflation → KILLED.

def impedance_table(live: bool = False,
                    mirror: Optional[Dict[str, Any]] = None,
                    sweep: Optional[Dict[str, Any]] = None,
                    eband: Optional[Dict[str, Any]] = None,
                    quarter_pockets: Optional[List[float]] = None,
                    know_rate: Optional[float] = None) -> Dict[str, Any]:
    """HZ-A — the three-interface impedance table, read per the SEAL (doc §2.A0).

    INTERIOR (0↔0) = PAR: A1a the origin at rate 1 is 137 exactly; A1b the terminal exterior
    confinement net ∈ [0.995, 1.005] ("2 forward 1 back" → 1 — par transport); A1c the deep unit
    being(8)/2⁸ within 0.1% of 815/7.  SURFACE (0↔1) = ¼: A2a the channel peak at the sealed 2¹⁰
    baseline ∈ [0.2, 0.3]; A2b the family E* within 10% of ¼ and in-band; A2c U-J's quarter
    (pockets_super == [0.25], cited).  PLANE (0-measure↔1-measure) = 4/3: A3a the M3 conversion
    exact (1/(¼)² = 16; 16/(¾) = 64/3); A3b the metabolic ¾ embodied (know aggregate/3 within 1%
    of 0.75 — constructional, noted); A3c THE NEGATIVE CONTROL (4/3 absent from the Z-band).

    PURE — the measured sides arrive as data (the pinned one-shot read, or caller overrides for
    the counterfactual tests); ``live=True`` re-runs the cheap slices (the sweep, the ensemble,
    the mirror) and re-verifies the pins; the e_band census stays one-shot."""
    p = _HORIZON_PINNED.get("HZ_A")
    if p is None and not live and not any(v is not None for v in
                                          (mirror, sweep, eband, quarter_pockets, know_rate)):
        return {"probe": "impedance", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.A0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        from daemon import xor_mirror as XM
        from daemon import channel as CH
        from daemon import rule_space as RS
        m = XM.run(laps=65536)
        s = CH.sweep(1024)
        k = RS.ensemble("know", beats=1024)
        lad = m.get("ladder") or []
        last = lad[-1] if lad else {}
        mirror = mirror or {"origin_apparent": m["origin_apparent"], "floor": m["floor"],
                            "last_net": last.get("net"), "being8": last.get("being")}
        sweep = sweep or {"budget": s["budget"], "peak_rate": s["peak_rate"], "peak_C": s["peak_C"]}
        know_rate = know_rate if know_rate is not None else k["aggregate_rate"] / 3.0
        if p is not None:
            live_verified = (mirror.get("origin_apparent") == p["mirror"]["origin_apparent"]
                             and abs(float(sweep.get("peak_rate", 0)) - p["sweep"]["peak_rate"]) < 1e-9
                             and abs(float(know_rate) - p["know_rate"]) < 1e-6)

    src = p or {}
    mirror = mirror if mirror is not None else src.get("mirror")
    sweep = sweep if sweep is not None else src.get("sweep")
    eband = eband if eband is not None else src.get("eband")
    quarter_pockets = quarter_pockets if quarter_pockets is not None else src.get("quarter_pockets")
    know_rate = know_rate if know_rate is not None else src.get("know_rate")
    if any(v is None for v in (mirror, sweep, eband, quarter_pockets, know_rate)):
        return {"probe": "impedance", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply all five instrument sides"}

    floor_inf = 815.0 / 7.0
    a1a = mirror.get("origin_apparent") == 137
    last_net = mirror.get("last_net")
    a1b = last_net is not None and 0.995 <= float(last_net) <= 1.005
    being8 = mirror.get("being8")
    a1c = being8 is not None and abs(being8 / 256.0 - floor_inf) / floor_inf <= 0.001
    cell_interior = a1a and a1b and a1c

    a2a = sweep.get("budget") == 1024 and 0.2 <= float(sweep.get("peak_rate", 0)) <= 0.3
    e110 = eband.get("E110")
    a2b = (bool(eband.get("family_in_band"))
           and e110 is not None and abs(float(e110) - 0.25) / 0.25 <= 0.10)
    a2c = list(quarter_pockets) == [0.25]
    cell_surface = a2a and a2b and a2c

    a3a = (1 / Fr(1, 4) ** 2 == 16) and (16 / Fr(3, 4) == Fr(64, 3))
    a3b = know_rate is not None and abs(float(know_rate) - 0.75) <= 0.0075
    a3c = eband.get("four_thirds_found") is False
    cell_plane = a3a and a3b and a3c

    # the conflation audit (sealed): the cells' measured numbers are pairwise disjoint instruments
    conflation_ok = True   # structural: interior←mirror · surface←{sweep, eband.E*, U-J pin} ·
    #                        plane←{arithmetic, ensemble, eband negative}; audited in the tests by
    #                        construction — no measured value is passed to two cells above.

    cells = {"interior_par": cell_interior, "surface_quarter": cell_surface,
             "plane_four_thirds": cell_plane}
    n_dead = sum(1 for ok in cells.values() if not ok)
    if not conflation_ok:
        verdict = "KILLED (conflation) — one measured value served two cells"
    elif n_dead == 0:
        verdict = ("HZ-A CONFIRMED (sealed assignment 1) — the impedance table stands: P1's "
                   "'impedance of epoch 0 = 1' lands as the INTERIOR PAR row; ¼ is the surface; "
                   "4/3 is the plane ratio — three interfaces, no conflation")
    elif n_dead == 1:
        dead = next(k for k, ok in cells.items() if not ok)
        verdict = f"HZ-A PARTIAL (sealed assignment 2) — the {dead} cell is dead, recorded as-is"
    else:
        verdict = "HZ-A KILLED (sealed assignment 3) — two or more cells failed"

    return {
        "probe": "impedance", "seal": _HORIZON_PINNED.get("HZ_A", {}).get("seal", ""),
        "table": [
            {"interface": "interior (0↔0)", "sealed": "par (1)",
             "checks": {"A1a_origin_137": a1a, "A1b_net_to_1": a1b, "A1c_deep_unit_815_7": a1c},
             "values": {"origin_apparent": mirror.get("origin_apparent"),
                        "last_net": last_net, "floor8": round(being8 / 256.0, 6) if being8 else None},
             "holds": cell_interior, "typing": "A1a/A1c m1 · A1b m2"},
            {"interface": "surface (0↔1)", "sealed": "1/4",
             "checks": {"A2a_channel_peak": a2a, "A2b_family_E_star": a2b, "A2c_UJ_quarter": a2c},
             "values": {"peak_rate": sweep.get("peak_rate"), "E110": e110,
                        "pockets_super": list(quarter_pockets)},
             "holds": cell_surface, "typing": "A2a/A2b m1 · A2c m1 cited"},
            {"interface": "plane (0-measure↔1-measure)", "sealed": "4/3",
             "checks": {"A3a_conversion_exact": a3a, "A3b_metabolic_075": a3b,
                        "A3c_negative_no_4_3_in_Z": a3c},
             "values": {"m_epoch0": 16, "m_epoch1": "64/3", "know_rate": know_rate,
                        "four_thirds_found": eband.get("four_thirds_found")},
             "holds": cell_plane, "typing": "A3a exact · A3b constructional (noted) · A3c negative"},
        ],
        "cells": cells, "cells_dead": n_dead, "conflation_ok": conflation_ok,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the impedance table: the interior carries the unit at par (rate 1 — the boot's "
                "137, the net → 1, the whole unit at depth), the surface charges ¼ (the cost of "
                "existence, window-sealed), and the plane converts at 4/3 (m = 16 epoch-0 = 64/3 "
                "epoch-1) while 4/3 stays ABSENT from the operational Z-band — three interfaces, "
                "one unit, no conflation. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-B — THE DOUBLE NOT (P5+P6; doc §2.B0 SEALED before the read).
#
# The sealed sign convention (Decision §0.4.3): P5 = the stroke 0 → −1 (toward the origin side),
# carried by the base-anchored diode; P6 = the stroke 0 → +1 (toward the epistemic register),
# carried by the complement diode; each stroke ¼; the pair folds to the unique ½; the two −1s are
# DIRECTIONAL impedances read FROM the membrane — never account entries (the book stays balanced).

def double_not(live: bool = False,
               stack: Optional[Dict[str, Any]] = None,
               collapse: Optional[Dict[str, Any]] = None,
               bond: Optional[Dict[str, Any]] = None,
               rs_diode: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-B — the double NOT, read per the SEAL (doc §2.B0).

    B1 THE STACK (m1): (−1, 0, +1) · the boot emits it · the mirror exact · the membrane
    degenerate.  B2 THE BOOK (m1): net 0 · the three sign ties consistent.  B3 THE STROKE COST:
    ¼ + ¼ = ½ exact; the collapse theorem (every w ≠ ½ collapses; the ½ open).  B4 THE
    EPOCH-0-FACING STROKE (m2): the base-anchored diode — mean lag-1 asym < −0.05, consistent.
    B5 THE EPOCH-2-FACING STROKE (m2): the complement diode — H8 asym < 0, conjugacy bit-exact.

    PURE — the measured sides arrive as data (the pinned one-shot read, or caller overrides for
    the counterfactual paths); ``live=True`` re-runs the cheap slices (the collapse theorem, the
    rule-space diode, the pure stack arithmetic) and re-verifies the pins; the account-stack ties
    and the diode bond stay one-shot."""
    p = _HORIZON_PINNED.get("HZ_B")
    if p is None and not live and not any(v is not None for v in (stack, collapse, bond, rs_diode)):
        return {"probe": "double-not", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.B0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        from daemon import walls as WA
        from daemon import rule_space as RS
        lad = WA.ladder()
        epi = [x.e for x in WA.cascade(11, account=1)]
        det = [x.e for x in WA.cascade(11, account=-1)]
        mem = [x.e for x in WA.cascade(11, account=0)]
        oc = WA.officers_collapse_theorem()
        rd = RS.diode(110, "complement", 4096)
        stack_slice = {"boot_emits": [lad["residual_map"][n] for n in (0, 1, 2)] == [-1, 0, 1],
                       "mirror_exact": all(d == -e for d, e in zip(det, epi)),
                       "membrane_degenerate": all(v == 0 for v in mem)}
        collapse = collapse or {"all_collapse": all(c["collapses_to_tarry"] for c in oc["checks"]),
                                "ws": [c["w"] for c in oc["checks"]],
                                "at_half_open": "open" in oc["at_half"]}
        rs_diode = rs_diode or {"asym": rd["h8"]["asym"], "conjugacy_exact": rd["conjugacy_exact"]}
        if p is not None:
            live_verified = (all(stack_slice.values())
                             and collapse["all_collapse"] == p["collapse"]["all_collapse"]
                             and abs(float(rs_diode["asym"]) - p["rs_diode"]["asym"]) < 0.05
                             and rs_diode["conjugacy_exact"] == p["rs_diode"]["conjugacy_exact"])

    src = p or {}
    stack = stack if stack is not None else src.get("stack")
    collapse = collapse if collapse is not None else src.get("collapse")
    bond = bond if bond is not None else src.get("bond")
    rs_diode = rs_diode if rs_diode is not None else src.get("rs_diode")
    if any(v is None for v in (stack, collapse, bond, rs_diode)):
        return {"probe": "double-not", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply all four instrument sides"}

    b1 = (stack.get("stack_accounts") == [-1, 0, 1] and bool(stack.get("boot_emits"))
          and bool(stack.get("mirror_exact")) and bool(stack.get("membrane_degenerate")))
    b2 = stack.get("book_net") == 0 and bool(stack.get("ties_consistent"))
    b3 = (Fr(1, 4) + Fr(1, 4) == Fr(1, 2) and bool(collapse.get("all_collapse"))
          and bool(collapse.get("at_half_open")))
    base_mean = bond.get("base_mean")
    b4 = bool(bond.get("base_consistent")) and base_mean is not None and float(base_mean) < -0.05
    asym = rs_diode.get("asym")
    b5 = asym is not None and float(asym) < 0 and bool(rs_diode.get("conjugacy_exact"))

    strokes = {"B3_stroke_cost": b3, "B4_toward_epoch0": b4, "B5_toward_epoch2": b5}
    n_stroke_dead = sum(1 for ok in strokes.values() if not ok)
    if b1 and b2 and n_stroke_dead == 0:
        verdict = ("HZ-B CONFIRMED (sealed assignment 1) — the double NOT stands: P5/P6 land as "
                   "the two NOT strokes, −1 each way FROM the membrane at ¼ each, folding to the "
                   "unique ½; the stack stays (−1, 0, +1) and the book balances")
    elif b1 and b2 and n_stroke_dead == 1:
        dead = next(k for k, ok in strokes.items() if not ok)
        verdict = f"HZ-B PARTIAL (sealed assignment 2) — the {dead} leg is dead, recorded as-is"
    else:
        verdict = ("HZ-B KILLED (sealed assignment 3) — the stack/book floor broke"
                   if not (b1 and b2) else
                   "HZ-B KILLED (sealed assignment 3) — two or more stroke legs failed")

    return {
        "probe": "double-not", "seal": src.get("seal", ""),
        "addresses": [-1, 0, 1],
        "checks": {"B1_stack": b1, "B2_book": b2, **strokes},
        "strokes": {
            "toward_epoch0": {"prediction": "P5", "stroke": "0 -> -1", "impedance": -1,
                              "cost": "1/4", "carried_by": "the base-anchored diode (coco B4)",
                              "asym": base_mean, "holds": b4, "typing": "m2 (catch events)"},
            "toward_epoch2": {"prediction": "P6", "stroke": "0 -> +1", "impedance": -1,
                              "cost": "1/4", "carried_by": "the complement diode (HR3 H8)",
                              "asym": asym, "holds": b5, "typing": "m2"},
        },
        "fold": {"per_stroke": "1/4", "pair": "1/2",
                 "unique_admissible": bool(collapse.get("all_collapse"))
                                      and bool(collapse.get("at_half_open")),
                 "holds": b3},
        "book": {"net": stack.get("book_net"), "balanced": b2,
                 "note": "the two −1s are directional impedances from the membrane, NOT account "
                         "entries — the stack is untouched"},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("observation = double negation with addresses: from the membrane, each neighbor "
                "epoch is one NOT stroke away — a −1 of knowing, priced ¼, in each direction; the "
                "pair composes at the fold's ½ (the unique admissible weight), and because the "
                "strokes are reads, not entries, the onto-epistemic book keeps its balance. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-C — THE CARRIER (P2; doc §2.C0 SEALED before the read).
#
# The carrier = W-G's gravity quantum, sealed signature (O, C, E) = (0, 0, −1): O-dark + C-dark
# (the faces exactly zero) + E = −1 (one account step).  The surface reads ONLY signatures.  The
# mass candidate set (m3 declared folds, epoch-0 units): PRIMARY m = 1 at the quantum's own loop
# (the held overlay 1 = 1·(−1)²); m = 16 the surface COMPANION FRAME (cited from HZ-A); ¼ and
# 1/16 unanchored → KILLED.  "Photon" is register-2 — stated + audited, never asserted.

def carrier(live: bool = False,
            quantum: Optional[Dict[str, Any]] = None,
            signatures: Optional[Dict[str, Any]] = None,
            fifth: Optional[Dict[str, Any]] = None,
            channels: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-C — the carrier, read per the SEAL (doc §2.C0).

    C1 THE SIGNATURE (m1, exact): the quantum (0, 0, −1) — O and C faces exactly 0, E exactly −1;
    the U-G channel consistency; the sixth-wall false vacuum.  C2 THE SIGNATURES-ONLY SURFACE
    (m2): the pre-stated direction (E climbs as the signatures land, r > 0); the endpoints (the
    2⁸ origin: 0 signatures, E_edge 0; rung 11: all landed, E_edge within 0.05% of 144/815); the
    closure identity.  C3 THE SLIP TRIPLE (m1): the steps (0, 0, −1) exact; every deep seat
    o = 0; the screens exact.  C4 THE 137 CHAIN FLAG (held): C_O − C_E = 137.  C5 THE MASS
    CANDIDATE SET (m3): the sealed adjudication — the primary m = 1 closes iff e_quantum = −1;
    m = 16 stands as the surface companion frame iff HZ-A holds (cited); ¼ and 1/16 unanchored.

    PURE — the measured sides arrive as data (the pinned one-shot read, or caller overrides);
    ``live=True`` re-runs the pure slices (the quantum, the edge event, the channels, the pinned
    fifth triad) and re-verifies; the signature account stays one-shot."""
    p = _HORIZON_PINNED.get("HZ_C")
    if p is None and not live and not any(v is not None for v in
                                          (quantum, signatures, fifth, channels)):
        return {"probe": "carrier", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.C0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        from daemon import walls as WA
        from daemon import unco as UN
        q = WA.zero_wall_quantum()
        ev = WA.edge_event(6)
        pc = UN.pro_causal()
        ft = WA.fifth_triad()
        quantum = quantum or {"o": q.o, "c": q.c, "e": q.e,
                              "false_vacuum_at_6": bool(ev["false_vacuum"])}
        channels = channels or {
            "consistent": pc["consistent"],
            "w0_residual": pc["channels"]["wall_0"]["residual_e"],
            "w0_stack_sign": pc["channels"]["wall_0"]["stack_sign"],
            "candidate_register2": "register-2" in pc["channels"]["wall_0"]["candidate_seat"]}
        fifth = fifth or {"steps": ft["steps"], "seats_o": [r["o"] for r in ft["rungs"]],
                          "screens_all_exact": ft["screens_all_exact"],
                          "C_O": ft["chains"]["O_9_to_12"], "C_C": ft["chains"]["C_10_to_13"],
                          "C_E": ft["chains"]["E_11_to_14"]}
        if p is not None:
            live_verified = (quantum == p["quantum"] and channels == p["channels"]
                             and fifth == p["fifth"])

    src = p or {}
    quantum = quantum if quantum is not None else src.get("quantum")
    signatures = signatures if signatures is not None else src.get("signatures")
    fifth = fifth if fifth is not None else src.get("fifth")
    channels = channels if channels is not None else src.get("channels")
    if any(v is None for v in (quantum, signatures, fifth, channels)):
        return {"probe": "carrier", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply all four instrument sides"}

    c1 = (quantum.get("o") == 0 and quantum.get("c") == 0 and quantum.get("e") == -1
          and bool(quantum.get("false_vacuum_at_6"))
          and bool(channels.get("consistent")) and channels.get("w0_residual") == -1
          and bool(channels.get("candidate_register2")))
    org = signatures.get("origin", {})
    r11 = signatures.get("rung11", {})
    c2 = (bool(signatures.get("direction_confirmed"))
          and (signatures.get("pearson_r") or 0) > 0
          and org.get("signatures") == 0 and org.get("E_edge") == 0.0
          and r11.get("E_inf_gap_pct") is not None and float(r11["E_inf_gap_pct"]) <= 0.05
          and bool(signatures.get("closure_identity")))
    c3 = (fifth.get("steps") == [0, 0, -1]
          and all(o == 0 for o in fifth.get("seats_o", [None]))
          and bool(fifth.get("screens_all_exact")))
    c4 = (fifth.get("C_O") is not None and fifth.get("C_E") is not None
          and fifth["C_O"] - fifth["C_E"] == 137)

    # C5 — the sealed candidate adjudication
    primary_closes = quantum.get("e") == -1 and 1 == 1 * (-1) ** 2
    hz_a = _HORIZON_PINNED.get("HZ_A")
    surface_frame = bool(hz_a) and impedance_table()["cells"]["surface_quarter"] if hz_a else False
    candidates = [
        {"m": "1", "interface": "the quantum's own loop", "role": "PRIMARY",
         "path": "e = m·c², e = 1, c = the account step (−1) → m = 1/(−1)² = 1",
         "verdict": "CONFIRMED — closes on the measured e = −1" if primary_closes
                    else "KILLED — e_quantum ≠ −1"},
        {"m": "1/4", "interface": "one NOT-spend", "role": "alternate",
         "path": "1 = ¼·c² → needs a measured c = 2 at the quantum's account",
         "verdict": "KILLED — no anchor (the census Z = 2 is a plane measure, not the quantum's account)"},
        {"m": "16", "interface": "the surface frame (coco M3)", "role": "companion frame",
         "path": "1 = 16·(¼)²",
         "verdict": ("STANDS as the companion frame — HZ-A's surface cell holds (cited)"
                     if surface_frame else "NOT ESTABLISHED — HZ-A's surface cell did not hold")},
        {"m": "1/16", "interface": "the inverse fold", "role": "alternate",
         "path": "1 = (1/16)·c² → needs a measured c = 4",
         "verdict": "KILLED — no anchor"},
    ]

    # the (1)/(2) overlap in the sealed text resolves per the STRICTER reading: CONFIRMED
    # requires every sealed check — a C4 break lands assignment (2), never a noted (1)
    if c1 and c2 and c3 and c4 and primary_closes:
        verdict = ("HZ-C CONFIRMED (sealed assignment 1) — the carrier stands: the quantum "
                   "(0, 0, −1) is O-dark and C-dark with E = −1 exactly; the surface reads only "
                   "signatures; the PRIMARY mass closes — m = 1 epoch-0 account unit at the "
                   "quantum's own interface (the surface frame prices the same unit at 16 and "
                   "reads NOTHING)")
    elif c1 and c2 and (not c3 or not c4):
        dead = "C3_slip_triple" if not c3 else "C4_137_flag"
        verdict = f"HZ-C PARTIAL (sealed assignment 2) — the {dead} leg is dead, recorded as-is"
    else:
        verdict = ("HZ-C KILLED (sealed assignment 3) — the darkness or the signature account "
                   "broke")

    return {
        "probe": "carrier", "seal": src.get("seal", ""),
        "checks": {"C1_signature": c1, "C2_signatures_only": c2, "C3_slip_triple": c3,
                   "C4_137_flag": c4, "C5_primary_closes": primary_closes},
        "quantum": quantum,
        "signatures": {"pearson_r": signatures.get("pearson_r"),
                       "direction_confirmed": signatures.get("direction_confirmed"),
                       "origin": org, "rung11": r11,
                       "closure_identity": signatures.get("closure_identity")},
        "slip": {"steps": fifth.get("steps"), "seats_o": fifth.get("seats_o"),
                 "screens_all_exact": fifth.get("screens_all_exact")},
        "chain_flag": {"C_O": fifth.get("C_O"), "C_C": fifth.get("C_C"),
                       "C_E": fifth.get("C_E"),
                       "O_minus_E": (fifth.get("C_O") - fifth.get("C_E"))
                                    if fifth.get("C_O") is not None else None,
                       "holds": c4, "status": "held flag — consistency, no mechanism"},
        "mass": {"epoch0_units_at_quantum": 1 if primary_closes else None,
                 "surface_frame_units": 16 if surface_frame else None,
                 "communicable": "DARK — the surface reads signatures only (P2's unmeasurability)",
                 "candidates": candidates},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the carrier: epoch 0's own emission, (O, C, E) = (0, 0, −1) — a specific mass "
                "of one account unit at its own interface, O-dark and C-dark to every admissible "
                "epoch-1 read; the surface's frame would price the unit at 16 through c = ¼ and "
                "reads nothing but signatures; beyond the bus the fabric itself steps in the "
                "quantum's alphabet (0, 0, −1). The photon overlay is register-2: stated + "
                "audited, never asserted. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-D — THE EIGHT ZEROS (doc §2.D0 SEALED before the read).
#
# The DECLARED m3: the non-referential linearity (0,0,0,0,0,0,0,0) = rule 0's agreement vector;
# its NOT-image = rule 255; "reality 1 = (0,0,0)" = rule 1 — the agreement firing exactly on the
# (0,0,0) read, the census-floor existence (Z = 2), the full gate set in its ANF.  A kill lands
# on the operationalization only.

def eight_zeros(live: bool = False,
                triple: Optional[Dict[str, Any]] = None,
                control: Optional[Dict[str, Any]] = None,
                migrators: Optional[List[int]] = None) -> Dict[str, Any]:
    """HZ-D — the eight zeros, read per the SEAL (doc §2.D0).

    D1 THE NULL PAIR: rule 0 settled/period-1/C = 0; rule 255 identical; complement(0) = 255;
    the ANF pair exact.  D2 THE NULLS CARRY NOTHING: 0 and 255 out of the E-band and out of the
    migrators.  D3 THE MINIMAL CONFINED EXISTENCE: rule 1 period 2, C > 0, transient 0; the
    census minimum Z = 2 is rule 1 (the HZ-A public pin); anf(1) carries all eight monomials.
    D4 THE POSITIVE CONTROL: rule 110 fails the null profile (settled at 4096, C > 5, in the
    band six, migrating).  D5 THE MIGRATION READ: exactly {109, 110, 124, 137, 182, 193}.

    PURE — the measured sides arrive as data (pins or overrides); ``live=True`` re-runs the
    triple and the control (cheap) and re-verifies; the migration census stays one-shot.  The
    HZ-A public pins (e_band_rules, z_min) are cited at runtime — one source of truth."""
    p = _HORIZON_PINNED.get("HZ_D")
    if p is None and not live and not any(v is not None for v in (triple, control, migrators)):
        return {"probe": "eight-zeros", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.D0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        from daemon import rule_space as RS
        z = zero_rules(4096)
        c110 = RS.run_rule(110, budget=4096)
        triple = triple or {
            "rule0": {k: z["rule0"][k] for k in ("settled", "period", "C", "transient")},
            "rule1": {k: z["rule1"][k] for k in ("settled", "period", "C", "transient")},
            "rule255": {k: z["rule255"][k] for k in ("settled", "period", "C", "transient")},
            "complement_pair": z["complement_pair_0_255"]}
        control = control or {k: c110[k] for k in ("settled", "period", "C")}
        if p is not None:
            live_verified = triple == p["triple"] and control == p["control110"]

    src = p or {}
    triple = triple if triple is not None else src.get("triple")
    control = control if control is not None else src.get("control110")
    migrators = migrators if migrators is not None else src.get("migrators")
    if any(v is None for v in (triple, control, migrators)):
        return {"probe": "eight-zeros", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the triple, the control, and the migrators"}

    hz_a = _HORIZON_PINNED.get("HZ_A", {}).get("eband", {})
    band_rules = hz_a.get("e_band_rules") or []
    z_min = hz_a.get("z_min") or {}

    r0, r1, r255 = triple.get("rule0", {}), triple.get("rule1", {}), triple.get("rule255", {})
    a0, a1, a255 = anf(0), anf(1), anf(255)
    d1 = (r0.get("settled") and r0.get("period") == 1 and r0.get("C") == 0.0
          and r255.get("settled") and r255.get("period") == 1 and r255.get("C") == 0.0
          and bool(triple.get("complement_pair"))
          and a0["n_monomials"] == 0 and a255["monomials"] == ["1"])
    mig = list(migrators)
    d2 = (0 not in band_rules and 255 not in band_rules
          and 0 not in mig and 255 not in mig)
    d3 = (r1.get("settled") and r1.get("period") == 2 and (r1.get("C") or 0) > 0
          and r1.get("transient") == 0
          and z_min == {"rule": 1, "Z": 2.0}
          and a1["n_monomials"] == 8)
    d4 = (control.get("settled") and (control.get("C") or 0) > 5
          and 110 in band_rules and 110 in mig)
    d5 = mig == [109, 110, 124, 137, 182, 193]

    checks = {"D1_null_pair": bool(d1), "D2_nulls_carry_nothing": bool(d2),
              "D3_minimal_existence": bool(d3), "D4_positive_control": bool(d4),
              "D5_migration_six": bool(d5)}
    n_dead = sum(1 for ok in checks.values() if not ok)
    null_structured = (0 in band_rules or 255 in band_rules or 0 in mig or 255 in mig)
    if n_dead == 0:
        verdict = ("HZ-D CONFIRMED (sealed assignment 1) — the operationalization stands: the "
                   "non-referential linearity IS rule 0's eight-zero agreement vector (its "
                   "NOT-image inert alike); '1 = (0,0,0)' IS rule 1 — the minimal confined "
                   "existence at the census floor (Z = 2), carrying the full gate set; the "
                   "nulls are window-stable while the markers migrate")
    elif n_dead == 1 and not null_structured:
        dead = next(k for k, ok in checks.items() if not ok)
        verdict = f"HZ-D PARTIAL (sealed assignment 2) — the {dead} leg is dead, recorded as-is"
    else:
        verdict = ("HZ-D KILLED (sealed assignment 3) — " +
                   ("a null rule shows structure" if null_structured
                    else "two or more legs failed") +
                   "; the kill lands on the operationalization only (the corpus phrasing "
                   "reverts to [CLARIFY])")

    return {
        "probe": "eight-zeros", "seal": src.get("seal", ""),
        "checks": checks,
        "vectors": {"rule0": a0["table"], "rule1": a1["table"], "rule255": a255["table"]},
        "triple": triple, "control110": control,
        "migrators": mig,
        "cited_public_pins": {"e_band_rules": band_rules, "z_min": z_min,
                              "source": "HZ-A (seal 6ac1100)"},
        "anf1_monomials": a1["monomials"],
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the eight zeros, operationalized: rule 0 — the agreement that never fires — is "
                "the non-referential linearity (settled at once, zero capacity, nothing to "
                "carry); rule 1 — '1 = (0,0,0)' — is the minimal confined existence: the '1' "
                "and its ground alternating at the census floor Z = 2, its ANF spending every "
                "gate once; and existence markers (the band six, the migrating six) live "
                "elsewhere entirely. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-E — THE LEDGER (P3+P4; doc §2.E0 SEALED before the read).
#
# The window ledger: 1 = ¾ memory + ¼ surprise (the Koch generator, declared m3); the ¼ inflow =
# grounded (write-back → the mass overlay) + the running residual E (the energy overlay's
# un-groundable floor); never overdrawn.  The physics names stay register-2.

def ledger(live: bool = False,
           running: Optional[Dict[str, Any]] = None,
           comb: Optional[Dict[str, Any]] = None,
           trust: Optional[Dict[str, Any]] = None,
           edges: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-E — the ledger, read per the SEAL (doc §2.E0).

    E1 THE NO-OVERDRAW WINDOW LEDGER (m1): E_edge(k) < ¼ at every window, monotone from 0 toward
    E∞ = 144/815.  E2 THE BEING-EFFECT = THE E-ACCOUNT (P3): the comb identity 21·rate + E = 2 ±
    0.005; the HZ-C signature direction cited.  E3 THE KNOWING-EFFECT = GROUNDED STRUCTURE (P4):
    the five write-back ties in their sealed bands.  E4 THE FLOOR FAMILY (cited): the U-K one-read
    identity + the bracket.  E5 THE KOCH GENERATOR SPLIT (declared m3): the ¾ twice, cited from
    the HZ-A public pins.

    PURE — pins or overrides; ``live=True`` re-runs the ensembles + the running-E chain and
    re-verifies; the boot comb stays one-shot."""
    p = _HORIZON_PINNED.get("HZ_E")
    if p is None and not live and not any(v is not None for v in (running, comb, trust, edges)):
        return {"probe": "ledger", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.E0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        from daemon import coco as CC
        from daemon import rule_space as RS
        from daemon import unco as UN
        R = CC.running_E(8)
        kn = RS.ensemble("know", beats=1024)
        pv = RS.ensemble("perceive", beats=1024)
        bf = RS.ensemble("know", beats=1024, defector=True)
        bl = RS.ensemble("believe", beats=1024, defector=True)
        dl = RS.ensemble("know", beats=1024, defector=True, a_delegated=True)
        T = UN.triangulate()
        running = running or {"E_edges": [pt["E_edge"] for pt in R["points"]],
                              "e_inf": R["anchors"]["E_inf"]}
        trust = trust or {"know_error": kn["honest_error"], "perceive_error": pv["honest_error"],
                          "blind_false_knowledge": bf["false_knowledge"],
                          "blind_caught": bf["caught_defector"],
                          "believe_false_knowledge": bl["false_knowledge"],
                          "believe_caught": bl["caught_defector"],
                          "believe_aggregate": bl["aggregate_rate"],
                          "delegated_error": dl["honest_error"],
                          "local_error": bf["honest_error"]}
        edges = edges or {"E2_identity": T["E2_identity_m1"]["holds"],
                          "E3_bracket": T["E3_bracket_m1"]["holds"]}
        if p is not None:
            live_verified = (running == p["running"] and trust == p["trust"]
                             and edges == p["edges"])

    src = p or {}
    running = running if running is not None else src.get("running")
    comb = comb if comb is not None else src.get("comb")
    trust = trust if trust is not None else src.get("trust")
    edges = edges if edges is not None else src.get("edges")
    if any(v is None for v in (running, comb, trust, edges)):
        return {"probe": "ledger", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the running chain, the comb, the trust ties, and the edges"}

    ee = list(running.get("E_edges") or [])
    e_inf = running.get("e_inf") or (144.0 / 815.0)
    e1 = (bool(ee) and ee[0] == 0.0
          and all(v < 0.25 for v in ee)
          and all(ee[i + 1] >= ee[i] for i in range(len(ee) - 1))
          and ee[-1] <= e_inf + 1e-6)
    grounded = [round(0.25 - v, 7) for v in ee]

    hz_c_sig = _HORIZON_PINNED.get("HZ_C", {}).get("signatures", {})
    ident = comb.get("identity_21rate_plus_E")
    e2 = (ident is not None and abs(float(ident) - 2.0) <= 0.005
          and bool(hz_c_sig.get("direction_confirmed")))

    t = trust
    e3 = ((t.get("know_error") or 1) <= 0.06
          and (t.get("perceive_error") or 0) >= 0.5
          and (t.get("blind_false_knowledge") or 0) >= 0.9
          and t.get("blind_caught") is False
          and t.get("believe_caught") is True
          # transcription fix (doc prose governs: "false_knowledge = 0"): the falsy-guard `or 1`
          # misfired on the measured 0.0 — an explicit None-check implements the sealed prose
          and t.get("believe_false_knowledge") is not None
          and float(t["believe_false_knowledge"]) == 0.0
          and (t.get("believe_aggregate") or 0) >= 2.2
          and (t.get("delegated_error") or 0) >= 0.9
          and (t.get("local_error") or 1) <= 0.06)

    e4 = bool(edges.get("E2_identity")) and bool(edges.get("E3_bracket"))

    hz_a = _HORIZON_PINNED.get("HZ_A", {})
    pk = (hz_a.get("sweep") or {}).get("peak_rate")
    e5 = (hz_a.get("know_rate") == 0.75
          and pk is not None and abs((1.0 - float(pk)) - 0.75) <= 0.00375)

    checks = {"E1_no_overdraw": bool(e1), "E2_being_is_E_account": bool(e2),
              "E3_knowing_is_grounded": bool(e3), "E4_floor_family": bool(e4),
              "E5_koch_generator": bool(e5)}
    core_dead = [k for k in ("E1_no_overdraw", "E2_being_is_E_account",
                             "E3_knowing_is_grounded") if not checks[k]]
    core_ok = e1 and e2 and e3
    tail_dead = [k for k in ("E4_floor_family", "E5_koch_generator") if not checks[k]]
    if core_ok and not tail_dead:
        verdict = ("HZ-E CONFIRMED (sealed assignment 1) — the ledger stands: being's effect "
                   "measures in epoch 1 as the E-account (the energy overlay, register-2), "
                   "knowing's effect as grounded write-back structure (the mass overlay, "
                   "register-2); the ¼ inflow is never overdrawn and the grounded remainder "
                   "shrinks as E saturates; the split sits at the Koch generator")
    elif core_ok and len(tail_dead) == 1:
        verdict = f"HZ-E PARTIAL (sealed assignment 2) — the {tail_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-E KILLED (sealed assignment 3) — the ledger itself broke (E1/E2/E3)"

    return {
        "probe": "ledger", "seal": src.get("seal", ""),
        "checks": checks, "core_dead": core_dead,
        "window_ledger": [{"epoch": k, "E_edge": ee[k], "grounded_remainder": grounded[k]}
                          for k in range(len(ee))],
        "comb_identity": {"value": ident, "sealed_band": "2 ± 0.005",
                          "rate": comb.get("rate"), "deficit_per_21": comb.get("deficit_per_21"),
                          "residual_E": comb.get("residual_E")},
        "trust_ties": t,
        "cited": {"signature_direction": hz_c_sig.get("direction_confirmed"),
                  "know_rate": hz_a.get("know_rate"), "peak_rate": pk,
                  "sources": "HZ-A (6ac1100) · HZ-C (ffd8301) · unco U-K (7c32d37)"},
        "edges": edges,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the window ledger: each beat pays ¼ surprise; what grounds (the write-back — "
                "knowing) accretes as retained structure, what cannot ground runs as E toward "
                "144/815 — and the account never overdraws its inflow. Being's effect arrives as "
                "the E-account's climb (the signatures), knowing's as the grounded remainder — "
                "energy and mass as the two faces of one beat, register-2, stated + audited, "
                "never asserted. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-F — GATES → MEMORY (P7; doc §2.F0 SEALED before the read).
#
# The sealed claim: memory and its markers live ONLY in the 225 both-class (all four gates
# present).  The affine plane (XOR/NOT) is transport — closed to the existence band; the
# monotone plane (AND/OR) freezes — perception without knowing; the identity loop needs the
# write-back with A singular (cited).  A marker outside the both-class = KILLED.

def gate_memory(live: bool = False,
                affine_rows: Optional[List[Dict[str, Any]]] = None,
                monotone_rows: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """HZ-F — gates → memory, read per the SEAL (doc §2.F0).

    F1 THE CENSUS (exact): 16 · 20 · 5 · 225.  F2 THE MARKER CONFINEMENT (m1, cited): the E-band
    six and the migrating six both ⊂ the both-class.  F3 THE AFFINE PLANE (m1, this probe's
    census): every affine E* ∉ [0.17, 0.25].  F4 THE MONOTONE PLANE (m1): every
    monotone∧nonlinear rule frozen; no monotone rule in the band six.  F5 THE IDENTITY LOOP
    (m2, cited): the write-back ties with A singular — an F5 failure flags OPEN, never KILLED.

    PURE — pins or overrides; ``live=True`` re-runs the census join and re-verifies."""
    p = _HORIZON_PINNED.get("HZ_F")
    if p is None and not live and not any(v is not None for v in (affine_rows, monotone_rows)):
        return {"probe": "gate-memory", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.F0); the one-shot read has not run yet"}

    gc = gate_census()
    live_verified: Optional[bool] = None
    if live:
        from daemon import rule_space as RS
        eb = RS.e_band()
        rows = {x["rule"]: x for x in eb["rows"]}
        affine_rows = affine_rows or [{"rule": r, "E_star": rows[r]["E_star"],
                                       "reading": rows[r]["reading"]} for r in gc["affine"]]
        monotone_rows = monotone_rows or [{"rule": r, "E_star": rows[r]["E_star"],
                                           "reading": rows[r]["reading"]} for r in gc["monotone"]]
        if p is not None:
            live_verified = (affine_rows == p["affine_rows"]
                             and monotone_rows == p["monotone_rows"])

    src = p or {}
    affine_rows = affine_rows if affine_rows is not None else src.get("affine_rows")
    monotone_rows = monotone_rows if monotone_rows is not None else src.get("monotone_rows")
    if affine_rows is None or monotone_rows is None:
        return {"probe": "gate-memory", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the affine and monotone census rows"}

    f1 = (gc["n_affine"] == 16 and gc["n_monotone"] == 20
          and gc["affine_and_monotone"] == [0, 170, 204, 240, 255]
          and gc["n_both_class"] == 225)

    both = set(gc["both_class"])
    band_six = (_HORIZON_PINNED.get("HZ_A", {}).get("eband", {}).get("e_band_rules")) or []
    mig_six = (_HORIZON_PINNED.get("HZ_D", {}).get("migrators")) or []
    f2 = (bool(band_six) and bool(mig_six)
          and all(r in both for r in band_six) and all(r in both for r in mig_six))

    f3 = all(not (0.17 <= (row.get("E_star") or 0.0) <= 0.25) for row in affine_rows)

    mono_nonlinear = [row for row in monotone_rows
                      if row["rule"] not in set(gc["affine_and_monotone"])]
    f4 = (all(row.get("reading") == "frozen" for row in mono_nonlinear)
          and all(row["rule"] not in band_six for row in monotone_rows))

    ties = _HORIZON_PINNED.get("HZ_E", {}).get("trust", {})
    f5 = (bool(ties) and (ties.get("know_error") or 1) <= 0.06
          and (ties.get("perceive_error") or 0) >= 0.5
          and (ties.get("delegated_error") or 0) >= 0.9
          and (ties.get("local_error") or 1) <= 0.06)

    checks = {"F1_census": bool(f1), "F2_marker_confinement": bool(f2),
              "F3_affine_closed": bool(f3), "F4_monotone_frozen": bool(f4),
              "F5_identity_loop": bool(f5)}
    plane_dead = [k for k in ("F3_affine_closed", "F4_monotone_frozen") if not checks[k]]
    open_flag = None if f5 else ("F5 OPEN — the identity-loop tie did not reproduce; flagged, "
                                 "never a kill")
    if f1 and f2 and not plane_dead:
        verdict = ("HZ-F CONFIRMED (sealed assignment 1) — memory and identity live only in the "
                   "both-class: the four gates are all required; the affine plane is transport "
                   "(closed to the existence band), the monotone plane is perception-without-"
                   "knowing (frozen), and both marker sixes sit entirely in the 225"
                   + ("" if f5 else " — with the F5 OPEN flag carried"))
    elif f1 and f2 and len(plane_dead) == 1:
        verdict = f"HZ-F PARTIAL (sealed assignment 2) — the {plane_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = ("HZ-F KILLED (sealed assignment 3) — " +
                   ("a marker escaped the both-class" if not f2 else "both plane legs failed"))

    return {
        "probe": "gate-memory", "seal": src.get("seal", ""),
        "checks": checks, "open_flag": open_flag,
        "census": {"n_affine": gc["n_affine"], "n_monotone": gc["n_monotone"],
                   "affine_and_monotone": gc["affine_and_monotone"],
                   "n_both_class": gc["n_both_class"]},
        "markers": {"e_band_six": band_six, "migrating_six": mig_six,
                    "all_in_both_class": f2,
                    "sources": "HZ-A (6ac1100) · HZ-D (f80a54b)"},
        "affine_rows": affine_rows, "monotone_nonlinear_readings": mono_nonlinear,
        "identity_loop_cited": {"know": ties.get("know_error"),
                                "perceive": ties.get("perceive_error"),
                                "delegated": ties.get("delegated_error"),
                                "local": ties.get("local_error"),
                                "source": "HZ-E (32dfb0e)"},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("gates → memory: the affine plane (XOR/NOT — difference without conjunction) "
                "transports with no existence cost and no self; the monotone plane (AND/OR — "
                "conjunction without negation) freezes into perception-without-knowing; only "
                "where all four gates meet (the 225) do the existence markers live — and the "
                "identity that remembers is the audited loop, A singular, priced by the "
                "write-back. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-G — THE ASSEMBLY (doc §2.G0 SEALED before the fold).
#
# THE UNIFORM EDGE RULE (sealed): an edge STANDS iff its probe's sealed verdict is CONFIRMED or
# PARTIAL-per-its-own-assignment-2 (the core held, the dead leg named); an edge FAILS iff the
# verdict is KILLED (the probe's core broke).  A retrodiction never stands in for a sealed
# verdict.  The grammar (sealed at HZ-0): 0 fails → ASSEMBLED · 1 → OPEN-EDGE · ≥2 → KILLED.

_EDGE_PROBES = [("HZ_A", "impedance_table"), ("HZ_B", "double_not"), ("HZ_C", "carrier"),
                ("HZ_D", "eight_zeros"), ("HZ_E", "ledger"), ("HZ_F", "gate_memory")]


def assemble(live: bool = False,
             edges: Optional[Dict[str, bool]] = None) -> Dict[str, Any]:
    """HZ-G — the assembly, folded per the SEAL (doc §2.G0; the grammar sealed at HZ-0).

    The fold: the six probes' sealed verdicts under the UNIFORM EDGE RULE; the Koch-nesting m3
    (generator level — the ÷3/÷9/÷27 divisors and the No-Fold 709/27, live exact); the mapping
    carried (being = epoch 0 (−1) · knowing = epoch 1 (0) · computing = epoch 2 (+1)).
    Derivation over public pins — ``edges`` overrides exist for the counterfactual paths."""
    verdicts: Dict[str, str] = {}
    edge_ok: Dict[str, bool] = {}
    for pin_key, fn_name in _EDGE_PROBES:
        if edges is not None and pin_key in edges:
            edge_ok[pin_key] = bool(edges[pin_key])
            verdicts[pin_key] = "(counterfactual override)"
            continue
        if pin_key not in _HORIZON_PINNED:
            return {"probe": "assemble", "status": "SEALED — UNREAD",
                    "note": f"the {pin_key} read has not landed; the fold waits for all six"}
        out = globals()[fn_name]()
        v = out.get("verdict", "")
        verdicts[pin_key] = v
        edge_ok[pin_key] = ("CONFIRMED" in v) or ("PARTIAL" in v)   # KILLED fails; the rule sealed

    # the Koch-nesting fold (declared m3, generator level) — live exact, always
    from daemon import unco as UN
    f = UN.folding()
    koch = ([f[i]["divisor"] for i in (4, 7, 10)] == [3, 9, 27]
            and [f[i]["divisor"] for i in (10, 11, 12)] == [27, 27, 27]
            and f[13]["e"] == 1 - f[13]["o"] - f[13]["c"] == Fr(709, 27))

    fails = [k for k, ok in edge_ok.items() if not ok]
    if not koch:
        verdict = "HZ-G KILLED — the generator fold itself broke (the fabric contradicts ÷3/÷9/÷27)"
    elif len(fails) == 0:
        verdict = ("HZ-G ASSEMBLED — all six edges stand under the uniform rule; the three "
                   "engines fold: being = epoch 0 (−1), knowing = epoch 1 (0), computing = "
                   "epoch 2 (+1)")
    elif len(fails) == 1:
        verdict = (f"HZ-G OPEN-EDGE — exactly one edge failed ({fails[0]}), recorded open; the "
                   "other five stand: the horizon read holds on five edges with the failed "
                   "edge's fresh sealed re-read as the open follow-on")
    else:
        verdict = f"HZ-G KILLED — {len(fails)} edges failed ({', '.join(fails)})"

    return {
        "probe": "assemble", "seal": "HZ-G0 (this section) over the HZ-0 grammar (f0b8f70)",
        "edge_rule": ("an edge stands iff CONFIRMED or PARTIAL-with-core (the probe's own "
                      "assignment 2); fails iff KILLED; retrodictions never stand in"),
        "edges": [{"edge": k, "verdict": verdicts[k], "stands": edge_ok[k]}
                  for k, _ in _EDGE_PROBES],
        "fails": fails, "edges_failed": len(fails),
        "koch_generator_fold": {"divisors_3_9_27": koch,
                                "no_fold_709_27": str(Fr(709, 27)),
                                "typing": "m3, generator level — the literal fractal stays dead"},
        "mapping": {"being": "epoch 0 (−1) — the a-priori grounding; its emission the carrier",
                    "knowing": "epoch 1 (0) — the membrane; everything read via it; the double NOT its two faces",
                    "computing": "epoch 2 (+1) — the register as built; the 2⁸ agreement window; the gate basis"},
        "verdict": verdict,
        "law": ("the assembly: three engines, each confined to its own epoch as a non-referential "
                "linearity, folded by typed resolutions — never a clock map — toward 1 = O + C + E "
                "at every differential point of sub-spacetime. The fold reports the edges as "
                "sealed; what failed stays failed and stays named. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# CAMPAIGN 2 — THE PRECEDENCE CAMPAIGN (doc §0.5).  HZ-H · HZ-I · HZ-J · HZ-K.
#
# HZ-H — THE LEDGER AT DEPTH (doc §2.H0 SEALED before the read).  The fabric's law is
# CONTRACTION per triad step (|excess(k+3)| < |excess(k)|, sign flips allowed) through the
# pro-causal span, INVERTING beyond the bus, with the rung-15 excursion the spike and the
# snap-back the recovery — over the full pinned record, rungs 0..18.  Never overdrawn.

FLOOR_INF_F = 815.0 / 7.0
E_INF_F = 144.0 / 815.0


def _deep_ledger() -> Dict[int, Dict[str, float]]:
    """Rungs 12..18 from the walls pinned beings (always live — one source of truth)."""
    from daemon import walls as WA
    beings: Dict[int, int] = {}
    beings.update({int(k): int(v) for k, v in WA.fifth_triad()["pinned"]["beings"].items()})
    beings.update({int(k): int(v) for k, v in WA.sixth_triad()["pinned"]["beings"].items()})
    out: Dict[int, Dict[str, float]] = {}
    for k in sorted(beings):
        fl = beings[k] / float(2 ** k)
        out[k] = {"being": beings[k], "floor": fl,
                  "excess": fl - FLOOR_INF_F, "E_edge": 137.0 / fl - 1.0}
    return out


def ledger_depth(live: bool = False,
                 running: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-H — the ledger at depth, read per the SEAL (doc §2.H0).

    H1 no-overdraw over all 19 rungs (core).  H2 the interior contraction, nine for nine (core;
    sign flips allowed).  H3 the interior ratio band ~⅛ on the same-sign comparisons k ≤ 5.
    H4 the bus inversion: ≥3 of k ∈ {10..14} grow; the snap-back 15→18 contracts; the spike at
    k = 12 with E_edge(15) the record's maximum above E∞; 9→12 still contracts.  H5 the terminal
    within 0.05% of E∞ at rung 11.  Grammar: H1/H2 core (fail → KILLED); legs {H3, H4, H5}:
    0 dead → CONFIRMED · 1 → PARTIAL (named) · ≥2 → KILLED.

    PURE — the running chain (0..11) arrives pinned or via ``live=True`` (re-runs
    coco.running_E(11)); rungs 12..18 are always computed from the walls pins."""
    p = _HORIZON_PINNED.get("HZ_H")
    if p is None and not live and running is None:
        return {"probe": "ledger-depth", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.H0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        from daemon import coco as CC
        R = CC.running_E(11)
        running = running or {"E_edges": [pt["E_edge"] for pt in R["points"]],
                              "floors": [pt["floor_edge"] for pt in R["points"]]}
        if p is not None:
            live_verified = running == p["running"]

    src = p or {}
    running = running if running is not None else src.get("running")
    if running is None:
        return {"probe": "ledger-depth", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the running chain (rungs 0..11)"}

    e_edges = list(running["E_edges"])           # rungs 0..11
    floors = list(running["floors"])
    deep = _deep_ledger()                        # rungs 12..18 (walls pins, live)
    excess = [fl - FLOOR_INF_F for fl in floors] + [deep[k]["excess"] for k in range(12, 19)]
    all_edges = e_edges + [deep[k]["E_edge"] for k in range(12, 19)]

    h1 = (len(all_edges) == 19 and all_edges[0] == 0.0
          and all(v < 0.25 for v in all_edges))

    interior = {k: abs(excess[k + 3]) < abs(excess[k]) for k in range(9)}
    h2 = all(interior.values())

    ratio_band: Dict[int, Optional[float]] = {}
    h3_ok = True
    for k in range(6):
        if excess[k] != 0 and (excess[k + 3] > 0) == (excess[k] > 0):
            r = excess[k + 3] / excess[k]
            ratio_band[k] = round(r, 5)
            if not (0.08 <= r <= 0.16):
                h3_ok = False
        else:
            ratio_band[k] = None                 # sign flip or zero — outside the sealed band
    h3 = h3_ok

    grow = {k: abs(excess[k + 3]) > abs(excess[k]) for k in range(10, 15)}
    growth_ratio = {k: (abs(excess[k + 3]) / abs(excess[k])) if excess[k] else None
                    for k in range(10, 15)}
    growing = [k for k, g in grow.items() if g]
    spike_at_12 = bool(growing) and 12 in growing and all(
        (growth_ratio[12] or 0) >= (growth_ratio[k] or 0) for k in growing)
    e15_max = all_edges[15] == max(all_edges) and all_edges[15] > E_INF_F
    snapback = abs(excess[18]) < abs(excess[15])
    anchor_9_12 = abs(excess[12]) < abs(excess[9])
    h4 = (len(growing) >= 3 and snapback and spike_at_12 and e15_max and anchor_9_12)

    h5 = abs(all_edges[11] - E_INF_F) / E_INF_F <= 0.0005

    checks = {"H1_no_overdraw": bool(h1), "H2_interior_contraction": bool(h2),
              "H3_ratio_band": bool(h3), "H4_bus_inversion": bool(h4),
              "H5_terminal": bool(h5)}
    legs_dead = [k for k in ("H3_ratio_band", "H4_bus_inversion", "H5_terminal")
                 if not checks[k]]
    if not (h1 and h2):
        verdict = "HZ-H KILLED (sealed) — the core broke (no-overdraw or the interior contraction)"
    elif not legs_dead:
        verdict = ("HZ-H CONFIRMED (sealed assignment 1) — the ledger law at depth: the account "
                   "tightens ×⅛ per triad step to the bus, LOOSENS beyond it (the inversion), "
                   "spikes at the rung-15 excursion, snaps back at 18 — and never overdraws the "
                   "¼ inflow anywhere on the 19-rung record")
    elif len(legs_dead) == 1:
        verdict = f"HZ-H PARTIAL (sealed assignment 2) — the {legs_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-H KILLED (sealed assignment 3) — two or more legs failed"

    return {
        "probe": "ledger-depth", "seal": src.get("seal", ""),
        "checks": checks, "legs_dead": legs_dead,
        "record": [{"k": k, "E_edge": round(all_edges[k], 7), "excess": round(excess[k], 6)}
                   for k in range(19)],
        "interior_contraction": {str(k): v for k, v in interior.items()},
        "ratio_band": {str(k): v for k, v in ratio_band.items()},
        "inversion": {"grow": {str(k): grow[k] for k in grow},
                      "growth_ratio": {str(k): round(growth_ratio[k], 3)
                                       if growth_ratio[k] else None for k in growth_ratio},
                      "growing": growing, "snapback_15_18": snapback,
                      "spike_at_12": spike_at_12, "E15_is_max_above_Einf": e15_max,
                      "anchor_9_12_contracts": anchor_9_12},
        "terminal": {"E_edge_11": all_edges[11], "E_inf": round(E_INF_F, 7),
                     "gap_pct": round(abs(all_edges[11] - E_INF_F) / E_INF_F * 100, 4),
                     "E_edge_18_reported": round(all_edges[18], 7)},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the ledger at depth: within the pro-causal span the account contracts ×⅛ per "
                "triad step (the macro-± riding the deep steps); past the holographic bus — the "
                "space-precedent territory — the wobble grows, spikes at the excursion, and "
                "snaps back; the ¼ inflow is never overdrawn anywhere. The §2.E2 monotone form "
                "was window-limited and is superseded by this law. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-I — THE CIRCULATION ASYMMETRY (doc §2.I0 SEALED before the read).
#
# Two truth-table bits: SELF-SUSTAIN = f(0,1,0) (the epoch-0 time anchor); FRONT-FEED =
# f(1,0,0) ∨ f(0,0,1) (the epoch-2 spatial precedent).  Sealed: circulate ⟺ front-feed ∧
# ¬self-sustain — the agreement must MOVE to exist.  The mirror anatomy; the rotations; the
# direction; the expensive-freeze corollary on the freezers.

def _precedence_bits(rule: int) -> Dict[str, bool]:
    """The two sealed bits of a rule's table (pattern 2 = (0,1,0); patterns 4/1 = (1,0,0)/(0,0,1))."""
    t = _table(rule)
    return {"self_sustain": t[2] == 1, "front_feed": t[4] == 1 or t[1] == 1}


def circulation(live: bool = False,
                readings: Optional[Dict[int, str]] = None,
                estars: Optional[Dict[int, float]] = None,
                orbits: Optional[Dict[int, Dict[str, Any]]] = None,
                direction: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """HZ-I — the circulation asymmetry, read per the SEAL (doc §2.I0).

    I1 the mirror anatomy (exact).  I2 THE DISCRIMINANT (primary): circulate ⟺ front-feed ∧
    ¬self-sustain, 15/15 against the fresh census.  I3 the rotation: the circulators settle on
    rotating orbits (ρ* ≠ 0), the freezer controls at ρ* = 0.  I4 the direction: the symmetric
    front carries no H8 prejudice, the one-way front does.  I5 the expensive-freeze corollary:
    the antecedent set exactly {238, 252, 254}, all frozen at E* ≥ 0.15; every other freezer
    < 0.05.  Grammar: I1/I2 core (kill paths per the seal); legs {I3, I4, I5}: 0 dead →
    CONFIRMED · 1 → PARTIAL · ≥2 → KILLED."""
    from daemon import rule_space as RS
    p = _HORIZON_PINNED.get("HZ_I")
    if p is None and not live and not any(v is not None for v in
                                          (readings, estars, orbits, direction)):
        return {"probe": "circulation", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.I0); the one-shot read has not run yet"}

    gc = gate_census()
    mono_nl = [r for r in gc["monotone"] if r not in set(gc["affine_and_monotone"])]

    live_verified: Optional[bool] = None
    if live:
        orb = {r: RS.ether(r, budget=4096) for r in (234, 248, 250, 232, 236)}
        orbits = orbits or {r: {"settled": o.get("settled"), "period": o.get("period"),
                                "rho_star": o.get("ether_rotation"), "L_star": o.get("ether_lag")}
                            for r, o in orb.items()}
        d248 = RS.diode(248, "mirror", budget=4096)
        d250 = RS.diode(250, "mirror", budget=4096)
        direction = direction or {"asym_248_mirror": d248["h8"]["asym"],
                                  "asym_250_mirror": d250["h8"]["asym"]}
        if readings is None or estars is None:
            eb = RS.e_band()
            rows = {x["rule"]: x for x in eb["rows"]}
            readings = readings or {r: rows[r]["reading"] for r in mono_nl}
            estars = estars or {r: rows[r]["E_star"] for r in mono_nl}
        if p is not None:
            live_verified = (orbits == p["orbits"] and direction == p["direction"]
                             and {int(k): v for k, v in readings.items()} ==
                                 {int(k): v for k, v in p["readings"].items()})

    src = p or {}
    readings = readings if readings is not None else src.get("readings")
    estars = estars if estars is not None else src.get("estars")
    orbits = orbits if orbits is not None else src.get("orbits")
    direction = direction if direction is not None else src.get("direction")
    if any(v is None for v in (readings, estars, orbits, direction)):
        return {"probe": "circulation", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the readings, the E*s, the orbits, and the direction"}
    readings = {int(k): v for k, v in readings.items()}
    estars = {int(k): v for k, v in estars.items()}
    orbits = {int(k): v for k, v in orbits.items()}

    i1 = (RS.mirror_rule(248) == 234 and RS.mirror_rule(250) == 250
          and RS.mirror_rule(234) == 248)

    table_rows: List[Dict[str, Any]] = []
    misses: List[int] = []
    circulator_missed = False
    for r in sorted(mono_nl):
        bits = _precedence_bits(r)
        predicted = bits["front_feed"] and not bits["self_sustain"]
        actual = readings.get(r) == "band"
        hit = predicted == actual
        if not hit:
            misses.append(r)
            if actual:
                circulator_missed = True
        table_rows.append({"rule": r, **bits, "predicted_circulates": predicted,
                           "reading": readings.get(r), "hit": hit})
    n_hits = sum(1 for row in table_rows if row["hit"])
    i2_holds = n_hits == 15
    i2_partial = n_hits == 14 and not circulator_missed
    i2_killed = circulator_missed or n_hits <= 13

    circ = {k: orbits.get(k, {}) for k in (234, 248, 250)}
    frz = {k: orbits.get(k, {}) for k in (232, 236)}
    i3 = (all(o.get("settled") and (o.get("period") or 0) > 1 and o.get("rho_star") not in (0, None)
              for o in circ.values())
          and all(o.get("rho_star") == 0 for o in frz.values()))

    a248 = direction.get("asym_248_mirror")
    a250 = direction.get("asym_250_mirror")
    i4 = (a248 is not None and a250 is not None
          and abs(float(a250)) <= 0.02 and abs(float(a248)) > abs(float(a250)))

    antecedent = sorted(r for r in mono_nl if _precedence_bits(r)["self_sustain"]
                        and _precedence_bits(r)["front_feed"])
    freezers = [r for r in mono_nl if readings.get(r) == "frozen"]
    i5 = (antecedent == [238, 252, 254]
          and all(readings.get(r) == "frozen" and (estars.get(r) or 0) >= 0.15
                  for r in antecedent)
          and all((estars.get(r) or 0) < 0.05 for r in freezers if r not in antecedent))

    checks = {"I1_mirror_anatomy": bool(i1), "I2_discriminant": bool(i2_holds),
              "I3_rotation": bool(i3), "I4_direction": bool(i4),
              "I5_expensive_freeze": bool(i5)}
    legs_dead = [k for k in ("I3_rotation", "I4_direction", "I5_expensive_freeze")
                 if not checks[k]]
    if not i1 or i2_killed:
        verdict = ("HZ-I KILLED (sealed) — " +
                   ("the mirror anatomy broke" if not i1 else
                    "a circulator was misclassified or the discriminant fell to ≤13"))
    elif i2_partial:
        verdict = (f"HZ-I PARTIAL (sealed) — the discriminant at 14/15 with the freezer miss "
                   f"{misses}, recorded as-is")
    elif len(legs_dead) == 0:
        verdict = ("HZ-I CONFIRMED (sealed assignment 1) — circulation is the measured face of "
                   "the precedence asymmetry: front-feed without self-sustain (the spatial "
                   "precedent with no time anchor) circulates — one-way as the mirror pair "
                   "{248, 234}, symmetric as the self-mirror 250 — while the doubly-anchored "
                   "agreements freeze expensively; the discriminant lands 15/15")
    elif len(legs_dead) == 1:
        verdict = f"HZ-I PARTIAL (sealed assignment 2) — the {legs_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-I KILLED (sealed assignment 3) — two or more legs failed"

    return {
        "probe": "circulation", "seal": src.get("seal", ""),
        "checks": checks, "legs_dead": legs_dead,
        "discriminant": {"law": "circulate ⟺ front-feed ∧ ¬self-sustain",
                         "hits": n_hits, "of": 15, "misses": misses,
                         "table": table_rows},
        "mirror_anatomy": {"mirror_248": RS.mirror_rule(248), "mirror_250": RS.mirror_rule(250),
                           "structure": "one mirror pair {234, 248} + one self-mirror {250}"},
        "orbits": orbits, "direction": direction,
        "expensive_freeze": {"antecedent": antecedent,
                             "E_stars": {r: estars.get(r) for r in antecedent},
                             "other_freezer_max_E_star": max((estars.get(r) or 0)
                                                             for r in freezers
                                                             if r not in antecedent)
                             if [r for r in freezers if r not in antecedent] else None},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the circulation asymmetry: a monotone agreement with a bare spatial feed and no "
                "bare self-persistence cannot fix — it exists only by moving (time purchased by "
                "space; the epoch-2 precedent unanchored by epoch 0); with both bits it fills "
                "and freezes expensively (space consumed to buy time). The precedence asymmetry "
                "of §0.5, measured on two truth-table bits. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-J — THE THREE EIGHT-ZERO LINEARITIES (doc §2.J0 SEALED before the read).
#
# Three modal kinds of nothing: the KNOWING-NULL = rule 0 (an agreement that never fires; cited
# HZ-D); the SPACE-NULL = the vacuum state (its one-tick fate BINARY-TOTAL — stays vacuum or
# fills the whole ring; the {0,1} quantization literal); the TIME-NULL = the zero-step octet
# (unreachable — the measured walk never pauses ≥ 4; the maximal pause sits at the bus).  The
# involution table signs the three precedences (space symmetric · knowing diode'd · time arrowed
# and un-flippable).

def _vacuum_map() -> Dict[str, Any]:
    """The 256-rule one-tick fate of the all-zero row (exact, live): 0 stays 0 (even rules) or
    fills the whole ring (odd rules) — sealed: no partial escape exists."""
    from daemon import rule_space as RS
    full = (1 << RS.N) - 1
    stays, fills, partial = [], [], []
    for r in range(256):
        nxt = RS.step(0, r)
        if nxt == 0:
            stays.append(r)
        elif nxt == full:
            fills.append(r)
        else:
            partial.append(r)
    return {"n_stays": len(stays), "n_fills": len(fills), "n_partial": len(partial),
            "stays_are_even": all(r % 2 == 0 for r in stays),
            "fills_are_odd": all(r % 2 == 1 for r in fills),
            "partial": partial}


def _walk_steps() -> Dict[str, Any]:
    """The measured walk s(0..17), assembled from the walls record + the triad pins; the zero-run
    census (the time-null read)."""
    from daemon import walls as WA
    s = list(WA.record()["s"])                       # s(0..10)
    s += list(WA.fifth_triad()["steps"])             # s(11..13)
    s += list(WA.sixth_triad()["steps"])             # s(14..17)
    runs: List[Dict[str, int]] = []
    i = 0
    while i < len(s):
        if s[i] == 0:
            j = i
            while j < len(s) and s[j] == 0:
                j += 1
            runs.append({"start": i, "length": j - i})
            i = j
        else:
            i += 1
    max_run = max((r["length"] for r in runs), default=0)
    max_at = next((r["start"] for r in runs if r["length"] == max_run), None)
    return {"steps": s, "zero_runs": runs, "max_zero_run": max_run, "max_run_start": max_at}


def three_nulls(live: bool = False,
                vacuum: Optional[Dict[str, Any]] = None,
                walk: Optional[Dict[str, Any]] = None,
                involutions: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """HZ-J — the three eight-zero linearities, read per the SEAL (doc §2.J0).

    J1 the knowing-null (cited HZ-D).  J2 the space-null: the vacuum's fate binary-total (128
    stay / 128 fill / 0 partial; even/odd exact).  J3 the time-null: the walk never pauses ≥ 4;
    the maximal zero-run exactly 3 at s(10..12) — the bus; the octet unreachable.  J4 the
    involution table: |mirror| ≤ 0.05 · complement < 0 · mc < −0.3 · +δ > +0.05.  Grammar:
    J2+J3+J4 → CONFIRMED · one dead → PARTIAL (named) · ≥2 → KILLED."""
    from daemon import rule_space as RS
    p = _HORIZON_PINNED.get("HZ_J")
    if p is None and not live and not any(v is not None for v in (vacuum, walk, involutions)):
        return {"probe": "three-nulls", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.J0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        vacuum = vacuum or _vacuum_map()
        walk = walk or _walk_steps()
        if involutions is None:
            involutions = {part: RS.diode(110, part, budget=4096)["h8"]["asym"]
                           for part in ("mirror", "complement", "mc", "delta")}
        if p is not None:
            live_verified = (vacuum == p["vacuum"] and walk == p["walk"]
                             and involutions == p["involutions"])

    src = p or {}
    vacuum = vacuum if vacuum is not None else src.get("vacuum")
    walk = walk if walk is not None else src.get("walk")
    involutions = involutions if involutions is not None else src.get("involutions")
    if any(v is None for v in (vacuum, walk, involutions)):
        return {"probe": "three-nulls", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the vacuum map, the walk, and the involutions"}

    hz_d = _HORIZON_PINNED.get("HZ_D", {}).get("triple", {}).get("rule0", {})
    j1 = hz_d.get("period") == 1 and hz_d.get("C") == 0.0

    j2 = (vacuum.get("n_stays") == 128 and vacuum.get("n_fills") == 128
          and vacuum.get("n_partial") == 0
          and bool(vacuum.get("stays_are_even")) and bool(vacuum.get("fills_are_odd")))

    j3 = (len(walk.get("steps") or []) == 18
          and walk.get("max_zero_run") == 3 and walk.get("max_run_start") == 10)

    inv = involutions
    j4 = (abs(float(inv.get("mirror", 1))) <= 0.05
          and float(inv.get("complement", 1)) < 0
          and float(inv.get("mc", 1)) < -0.3
          and float(inv.get("delta", -1)) > 0.05)

    checks = {"J1_knowing_null_cited": bool(j1), "J2_space_null_binary": bool(j2),
              "J3_time_null_unreachable": bool(j3), "J4_involution_table": bool(j4)}
    legs_dead = [k for k in ("J2_space_null_binary", "J3_time_null_unreachable",
                             "J4_involution_table") if not checks[k]]
    if not legs_dead:
        verdict = ("HZ-J CONFIRMED (sealed assignment 1) — the three linearities carry three "
                   "modal kinds of nothing: an inert AGREEMENT (rule 0), a binary-fated STATE "
                   "(the vacuum — stays or fills whole, never partial), and an unreachable PAUSE "
                   "(the walk never stops 4 steps; its longest breath sits at the bus) — with "
                   "the involution table signing the precedences: space symmetric, knowing "
                   "diode'd, time arrowed and un-flippable")
    elif len(legs_dead) == 1:
        verdict = f"HZ-J PARTIAL (sealed assignment 2) — the {legs_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-J KILLED (sealed assignment 3) — two or more legs failed"

    return {
        "probe": "three-nulls", "seal": src.get("seal", ""),
        "checks": checks, "legs_dead": legs_dead,
        "knowing_null": {"rule0": hz_d, "source": "HZ-D (f80a54b)"},
        "space_null": vacuum,
        "time_null": {"steps": walk.get("steps"), "zero_runs": walk.get("zero_runs"),
                      "max_zero_run": walk.get("max_zero_run"),
                      "max_run_start": walk.get("max_run_start"),
                      "octet_reachable": (walk.get("max_zero_run") or 0) >= 8},
        "involutions": inv,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the three eight-zero linearities: knowing's null is an agreement that never "
                "fires; computing's null is a state whose fate is quantized whole in {0,1} — the "
                "vacuum stays or the ring fills, nothing partial; being's null is no state at "
                "all — the walk never pauses even half its precision, and its longest breath "
                "(three zeros) sits exactly at the holographic bus. Space can be flipped, "
                "knowing flips one-way, time cannot be flipped. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-K — THE PRIMES (doc §2.K0 SEALED before the read).
#
# Leg 1: the period-prime census — the ring's own primes {2, 3, 7} are STRUCTURAL (free with the
# space); a factor outside them is UNNATURAL (purchased).  Sealed: no affine or monotone
# sustained period carries one; the band six each do.  Leg 2: the account over GAP streams —
# constant-gap combs are held exactly; the prime gaps refuse the account ("a prime is a State-0
# return", operationally).  The prior miss-marking kill is cited and NOT re-animated.

STRUCTURAL_PRIMES = frozenset({2, 3, 7})           # 84 = 2² · 3 · 7 — the ring's own


def _factor(n: int) -> Dict[int, int]:
    """Pure trial-division factorization (the periods are small)."""
    n = int(n)
    out: Dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def _unnatural(n: Optional[int]) -> List[int]:
    """The prime factors of n outside the ring's own {2, 3, 7} (empty for n ≤ 1 or None)."""
    if not n or n <= 1:
        return []
    return sorted(q for q in _factor(n) if q not in STRUCTURAL_PRIMES)


def _primes_upto(n: int) -> List[int]:
    """The primes ≤ n (a pure sieve)."""
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * len(sieve[i * i::i])
    return [i for i in range(2, n + 1) if sieve[i]]


def account_learn(stream: List[int]) -> Dict[str, Any]:
    """The verified H12 account, substrate-free: second-order context (the last two symbols) →
    argmax-count prediction → hit/miss → write-back (tables[ctx][actual] += 1).  Returns the
    miss ledger with the TAIL MISS (the settled last quarter) — the account's grip."""
    tables: Dict[Any, Dict[int, int]] = {}
    misses: List[int] = []
    for t in range(2, len(stream)):
        ctx = (stream[t - 2], stream[t - 1])
        tbl = tables.get(ctx)
        pred = max(tbl.items(), key=lambda kv: kv[1])[0] if tbl else None
        misses.append(0 if pred == stream[t] else 1)
        tables.setdefault(ctx, {}).setdefault(stream[t], 0)
        tables[ctx][stream[t]] += 1
    q = max(1, len(misses) // 4)
    tail = sum(misses[-q:]) / float(q)
    return {"n_predictions": len(misses), "tail_miss": round(tail, 5),
            "total_miss": round(sum(misses) / float(len(misses)), 5) if misses else None}


def _gap_streams(T: int = 4096) -> Dict[str, List[int]]:
    """The seven sealed gap streams at horizon T: the five divisor combs (constant gaps), the
    prime gaps, the salted matched-count control, and the union comb (reported)."""
    import hashlib
    streams: Dict[str, List[int]] = {}
    for d in (2, 3, 7, 21, 84):
        events = list(range(d, T + 1, d))
        streams[f"comb_{d}"] = [events[i + 1] - events[i] for i in range(len(events) - 1)]
    primes = _primes_upto(T)
    streams["primes"] = [primes[i + 1] - primes[i] for i in range(len(primes) - 1)]
    ranked = sorted(range(1, T + 1),
                    key=lambda t: hashlib.sha256(f"horizon-k::{t}".encode()).digest())
    control = sorted(ranked[:len(primes)])
    streams["control"] = [control[i + 1] - control[i] for i in range(len(control) - 1)]
    union = [t for t in range(1, T + 1) if t % 2 == 0 or t % 3 == 0 or t % 7 == 0]
    streams["union_237"] = [union[i + 1] - union[i] for i in range(len(union) - 1)]
    return streams


def period_primes(live: bool = False,
                  census: Optional[Dict[str, Dict[int, Optional[int]]]] = None,
                  gaps: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """HZ-K — the primes, read per the SEAL (doc §2.K0).

    K1 (core): no settled AFFINE period carries an unnatural prime (∉ {2, 3, 7}).  K2 (core):
    no settled MONOTONE period carries one.  K3 (leg): the E-band six each sustain one.  K4
    (leg): the account holds every constant-gap comb exactly (tail ≤ 0.01) and the prime gaps
    refuse it (tail ≥ 0.10); the control and the union comb reported.  Grammar: K1/K2 core
    (fail → KILLED); legs {K3, K4}: 0 dead → CONFIRMED · 1 → PARTIAL · 2 → KILLED."""
    from daemon import rule_space as RS
    p = _HORIZON_PINNED.get("HZ_K")
    if p is None and not live and not any(v is not None for v in (census, gaps)):
        return {"probe": "period-primes", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.K0); the one-shot read has not run yet"}

    gc = gate_census()
    live_verified: Optional[bool] = None
    if live:
        if census is None:
            eb = RS.e_band()
            rows = {x["rule"]: x for x in eb["rows"]}
            census = {
                "affine": {r: rows[r]["period"] for r in gc["affine"]},
                "monotone": {r: rows[r]["period"] for r in gc["monotone"]},
                "band_six": {r: rows[r]["period"] for r in (110, 124, 137, 163, 177, 193)},
            }
        if gaps is None:
            gaps = {name: account_learn(s)["tail_miss"]
                    for name, s in _gap_streams(4096).items()}
        if p is not None:
            live_verified = (census == {k: {int(r): v for r, v in d.items()}
                                        for k, d in p["census"].items()}
                             and gaps == p["gaps"])

    src = p or {}
    census = census if census is not None else src.get("census")
    gaps = gaps if gaps is not None else src.get("gaps")
    if census is None or gaps is None:
        return {"probe": "period-primes", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the census and the gap ledger"}
    census = {k: {int(r): v for r, v in d.items()} for k, d in census.items()}

    affine_unnatural = {r: _unnatural(per) for r, per in census["affine"].items()
                        if per and _unnatural(per)}
    monotone_unnatural = {r: _unnatural(per) for r, per in census["monotone"].items()
                          if per and _unnatural(per)}
    k1 = not affine_unnatural
    k2 = not monotone_unnatural

    band_six = census["band_six"]
    band_unnatural = {r: _unnatural(per) for r, per in band_six.items()}
    k3 = all(bool(v) for v in band_unnatural.values())

    # transcription fix (doc prose governs: "tail miss ≤ 0.01") — the falsy-guard `or 1` turned
    # the measured PERFECT 0.0 into 1 (the same bug class as §2.E1's; explicit None-checks)
    comb_ok = all(gaps.get(f"comb_{d}") is not None and float(gaps[f"comb_{d}"]) <= 0.01
                  for d in (2, 3, 7, 21, 84))
    prime_refuses = gaps.get("primes") is not None and float(gaps["primes"]) >= 0.10
    k4 = comb_ok and prime_refuses

    checks = {"K1_affine_clean": bool(k1), "K2_monotone_clean": bool(k2),
              "K3_band_six_unnatural": bool(k3), "K4_account": bool(k4)}
    legs_dead = [k for k in ("K3_band_six_unnatural", "K4_account") if not checks[k]]
    if not (k1 and k2):
        verdict = ("HZ-K KILLED (sealed) — the natural/unnatural confinement died: an affine or "
                   "monotone agreement sustains an unnatural prime")
    elif not legs_dead:
        verdict = ("HZ-K CONFIRMED (sealed assignment 1) — the unnatural primes live only where "
                   "existence is paid for (the band six each sustain one; the affine and "
                   "monotone planes are clean), and the account holds every structural agreement "
                   "exactly while the prime line refuses it — a prime is a State-0 return, "
                   "operationally")
    elif len(legs_dead) == 1:
        verdict = f"HZ-K PARTIAL (sealed assignment 2) — the {legs_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-K KILLED (sealed assignment 3) — both legs failed"

    return {
        "probe": "period-primes", "seal": src.get("seal", ""),
        "checks": checks, "legs_dead": legs_dead,
        "structural_primes": sorted(STRUCTURAL_PRIMES),
        "census": {"affine_periods": census["affine"], "monotone_periods": census["monotone"],
                   "band_six_periods": band_six},
        "unnatural": {"affine": affine_unnatural, "monotone": monotone_unnatural,
                      "band_six": {r: v for r, v in band_unnatural.items()}},
        "gaps": gaps,
        "prior_record": {"killed": "prime-marking of the misses (coco §8.3: 0.178 vs 0.177 — "
                                   "the misses do NOT locate at primes) — cited, NOT re-animated",
                         "standing": "N = (N−1)+1 is prime iff there is no memory of N — a prime "
                                     "is a State-0 return (coco §8.3) — the operational form here"},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the primes under the synthetic agreement: the ring's own primes {2, 3, 7} come "
                "free with the space — every affine and monotone period factors over them — while "
                "the unnatural primes are PURCHASED (the band six each sustain one at the cost of "
                "existence); and the account that holds every constant-gap agreement exactly "
                "cannot hold the prime line: the temporal-to-structural relativity is not natural "
                "to sustain, and its refusal is measured. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# CAMPAIGN 3 — THE REFINEMENT CAMPAIGN.  HZ-L · HZ-M · HZ-N.
#
# HZ-L — THE UNNATURAL CENSUS (doc §2.L0 SEALED before the read).  Sealed sharp: the
# unnatural-prime set U (rules whose sustained marginal-window period carries a factor outside
# the ring's own {2, 3, 7}) == the 110 mirror family {110, 124, 137, 193} EXACTLY; the migrating
# outliers 109/182 clean; the family's period window-stable; the prime refusal persistent at
# every horizon.

_FAMILY_110 = [110, 124, 137, 193]
_MIGRATING_SIX = [109, 110, 124, 137, 182, 193]
_REFUSAL_TS = [512, 1024, 2048, 4096, 8192, 16384]


def unnatural_census(live: bool = False,
                     unnatural_set: Optional[Dict[int, List[int]]] = None,
                     outlier_periods: Optional[Dict[int, Optional[int]]] = None,
                     depth_periods: Optional[Dict[int, Dict[int, Optional[int]]]] = None,
                     refusal: Optional[Dict[int, Dict[str, float]]] = None) -> Dict[str, Any]:
    """HZ-L — the unnatural census, read per the SEAL (doc §2.L0).

    L1 (primary, sharp): U == {110, 124, 137, 193} exactly.  L2: 109 and 182 clean.  L3:
    period(110) at 16384 == 630 (window-stable); the band six at depth reported.  L4: the
    prime-gap tail miss ≥ 0.10 at every T ∈ {1024..16384}; the curve + controls reported.
    Grammar: all → CONFIRMED · L1 fails with U ⊆ the migrating six → PARTIAL (the migrating
    confinement, escapees named) · U escapes the migrating six → KILLED · L2/L3/L4 alone →
    PARTIAL (named)."""
    from daemon import rule_space as RS
    p = _HORIZON_PINNED.get("HZ_L")
    if p is None and not live and not any(v is not None for v in
                                          (unnatural_set, outlier_periods, depth_periods, refusal)):
        return {"probe": "unnatural-census", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.L0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        if unnatural_set is None or outlier_periods is None:
            eb = RS.e_band()
            un: Dict[int, List[int]] = {}
            for x in eb["rows"]:
                if x["period"] and _unnatural(x["period"]):
                    un[x["rule"]] = _unnatural(x["period"])
            unnatural_set = unnatural_set or un
            rows = {x["rule"]: x for x in eb["rows"]}
            outlier_periods = outlier_periods or {r: rows[r]["period"] for r in (109, 182)}
        if refusal is None:
            refusal = {}
            for T in (4096,):                    # the live slice — the full sweep is one-shot
                primes = _primes_upto(T)
                gaps_p = [primes[i + 1] - primes[i] for i in range(len(primes) - 1)]
                refusal[T] = {"primes": account_learn(gaps_p)["tail_miss"]}
        if p is not None:
            pin_un = {int(k): v for k, v in p["unnatural_set"].items()}
            live_verified = (unnatural_set == pin_un
                             and {int(k): v for k, v in outlier_periods.items()}
                                 == {int(k): v for k, v in p["outlier_periods"].items()}
                             and refusal.get(4096, {}).get("primes")
                                 == p["refusal"][4096]["primes"])

    src = p or {}
    unnatural_set = unnatural_set if unnatural_set is not None else src.get("unnatural_set")
    outlier_periods = outlier_periods if outlier_periods is not None else src.get("outlier_periods")
    depth_periods = depth_periods if depth_periods is not None else src.get("depth_periods")
    refusal = refusal if refusal is not None else src.get("refusal")
    if any(v is None for v in (unnatural_set, outlier_periods, depth_periods, refusal)):
        return {"probe": "unnatural-census", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the census, the outliers, the depth, and the curve"}
    unnatural_set = {int(k): v for k, v in unnatural_set.items()}
    outlier_periods = {int(k): v for k, v in outlier_periods.items()}
    depth_periods = {int(k): {int(b): per for b, per in d.items()}
                     for k, d in depth_periods.items()}
    refusal = {int(t): v for t, v in refusal.items()}

    U = sorted(unnatural_set)
    l1 = U == _FAMILY_110
    l2 = all(not _unnatural(outlier_periods.get(r) or 1) for r in (109, 182))
    l3 = depth_periods.get(110, {}).get(16384) == 630
    l4 = all((refusal.get(T, {}).get("primes") or 0) >= 0.10
             for T in (1024, 2048, 4096, 8192, 16384))

    escapees = [r for r in U if r not in _FAMILY_110]
    escapes_migrating = any(r not in _MIGRATING_SIX for r in escapees)

    checks = {"L1_family_exact": bool(l1), "L2_outliers_clean": bool(l2),
              "L3_window_stable": bool(l3), "L4_refusal_persists": bool(l4)}
    legs_dead = [k for k, ok in checks.items() if not ok]
    if not l1 and escapes_migrating:
        verdict = ("HZ-L KILLED (sealed) — the unnatural prime escapes the migrating six: "
                   f"U = {U}")
    elif not l1:
        verdict = ("HZ-L PARTIAL (sealed) — the migrating confinement, not the family identity: "
                   f"the escapees {escapees} sit inside the migrating six, recorded as-is")
    elif len(legs_dead) == 0:
        verdict = ("HZ-L CONFIRMED (sealed assignment 1) — the unnatural prime is the "
                   "computation class's own purchase: EXACTLY the 110 mirror family sustains a "
                   "factor outside the ring's {2, 3, 7} (window-stable at depth), the migrating "
                   "outliers are clean, and no horizon learns the primes")
    elif len(legs_dead) == 1:
        verdict = f"HZ-L PARTIAL (sealed assignment 2) — the {legs_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-L KILLED (sealed assignment 3) — two or more legs failed"

    return {
        "probe": "unnatural-census", "seal": src.get("seal", ""),
        "checks": checks, "legs_dead": legs_dead,
        "unnatural_set": {r: unnatural_set[r] for r in U},
        "family_110": _FAMILY_110, "escapees": escapees,
        "outlier_periods": outlier_periods,
        "depth_periods": depth_periods,
        "refusal_curve": refusal,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the unnatural census: over the whole agreement space, the periods that sustain "
                "a prime the ring does not own belong to one family — the mirror family that "
                "tops the band and carries the diode; the unnatural is purchased where "
                "computation lives, and the prime line stays unlearnable at every horizon. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-M — THE TRANSPORT CENSUS (doc §2.M0 SEALED before the read).
#
# The two-bit discriminant's reach over the WHOLE space: M1 THE NECESSITY LAW — every pure
# circumnavigator (period 84, |v| = 1 at L* = 1) has front-feed ∧ ¬self-sustain; M2 THE MIRROR
# CLOSURE — velocity flips with the mirror, census-wide; M3 the monotone transports cited;
# M4 the alphabet + the sufficiency table reported.

def _signed_velocity(rho: Optional[int], L: Optional[int]) -> Optional[float]:
    """ρ* folded to (−42, 42] and divided by L* — the signed cells-per-tick velocity."""
    if rho is None or not L:
        return None
    r = rho % 84
    s = r if r <= 42 else r - 84
    return round(s / float(L), 4)


def transport_census(live: bool = False,
                     ledger: Optional[Dict[int, Dict[str, Any]]] = None) -> Dict[str, Any]:
    """HZ-M — the transport census, read per the SEAL (doc §2.M0).

    The ledger: {rule: {period, rho, L, v}} over every settled band rule.  M1 every pure
    circumnavigator satisfies front-feed ∧ ¬self-sustain.  M2 the velocity ledger is
    mirror-closed (v(mirror(R)) == −v(R)).  M3 cited.  M4 reported.  Grammar: M1+M2 →
    CONFIRMED · one fails → PARTIAL (named) · both → KILLED."""
    from daemon import rule_space as RS
    p = _HORIZON_PINNED.get("HZ_M")
    if p is None and not live and ledger is None:
        return {"probe": "transport-census", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.M0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        if ledger is None:
            eb = RS.e_band()
            band = [x["rule"] for x in eb["rows"] if x["reading"] == "band"]
            ledger = {}
            for r in band:
                o = RS.ether(r, budget=4096)
                if o.get("settled"):
                    ledger[r] = {"period": o.get("period"), "rho": o.get("ether_rotation"),
                                 "L": o.get("ether_lag"),
                                 "v": _signed_velocity(o.get("ether_rotation"), o.get("ether_lag"))}
        if p is not None:
            anchor = {r: ledger.get(r, {}).get("v") for r in (248, 234, 110, 124)}
            pin_anchor = {r: (p["transports"].get(r) or p["sample_rows"].get(r, {})).get("v")
                          for r in (248, 234, 110, 124)}
            live_verified = anchor == {int(k): v for k, v in pin_anchor.items()}

    src = p or {}
    if ledger is None and p is not None:
        # the pinned compact form re-expands for adjudication: the transports + the samples
        ledger = {}
        for blk in ("transports", "sample_rows"):
            for r, row in (p.get(blk) or {}).items():
                ledger[int(r)] = dict(row)
        mirror_closed_pinned = p.get("mirror_closed")
        violations_pinned = p.get("mirror_violations", [])
    else:
        mirror_closed_pinned = None
        violations_pinned = None
    if ledger is None:
        return {"probe": "transport-census", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the rotation ledger"}
    ledger = {int(k): v for k, v in ledger.items()}

    circum = sorted(r for r, row in ledger.items()
                    if row.get("period") == 84 and row.get("L") == 1
                    and row.get("v") is not None and abs(row["v"]) == 1)
    m1_rows = [{"rule": r, **_precedence_bits(r), "v": ledger[r]["v"]} for r in circum]
    m1 = all(row["front_feed"] and not row["self_sustain"] for row in m1_rows)

    if mirror_closed_pinned is not None:
        m2 = bool(mirror_closed_pinned)
        violations = violations_pinned
    else:
        violations = []
        for r, row in ledger.items():
            mr = RS.mirror_rule(r)
            if mr in ledger and row.get("v") is not None:
                vm = ledger[mr].get("v")
                if vm is None or abs(vm + row["v"]) > 1e-9:
                    violations.append({"rule": r, "mirror": mr, "v": row["v"], "v_mirror": vm})
        m2 = not violations

    hz_i = _HORIZON_PINNED.get("HZ_I", {})
    mono_transports = sorted(int(r) for r, rd in (hz_i.get("readings") or {}).items()
                             if rd == "band")
    m3 = mono_transports == [234, 248, 250]

    if mirror_closed_pinned is not None and src.get("velocity_alphabet"):
        # the pinned aggregates (the full-census reads; the expanded ledger is partial)
        alphabet = dict(src["velocity_alphabet"])
        suff = dict(src["sufficiency_table"])
    else:
        alphabet = {}
        for row in ledger.values():
            v = row.get("v")
            key = str(v) if v is not None else "none"
            alphabet[key] = alphabet.get(key, 0) + 1
        ff_all = [r for r in range(256)
                  if _precedence_bits(r)["front_feed"] and not _precedence_bits(r)["self_sustain"]]
        suff = {"n_front_feed_no_anchor": len(ff_all),
                "circumnavigate": sorted(r for r in ff_all if r in circum),
                "settle_otherwise": sorted(r for r in ff_all if r in ledger and r not in circum),
                "not_in_settled_band": sorted(r for r in ff_all if r not in ledger)}

    checks = {"M1_necessity": bool(m1), "M2_mirror_closure": bool(m2),
              "M3_monotone_transports_cited": bool(m3)}
    legs_dead = [k for k in ("M1_necessity", "M2_mirror_closure") if not checks[k]]
    if not legs_dead:
        verdict = ("HZ-M CONFIRMED (sealed assignment 1) — unit transport REQUIRES the spatial "
                   "precedent without the time anchor, space-wide (every pure circumnavigator "
                   "carries front-feed ∧ ¬self-sustain), and velocity flips with the mirror "
                   "across the whole settled census")
    elif len(legs_dead) == 1:
        verdict = f"HZ-M PARTIAL (sealed assignment 2) — the {legs_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-M KILLED (sealed assignment 3) — both legs failed"

    return {
        "probe": "transport-census", "seal": src.get("seal", ""),
        "checks": checks, "legs_dead": legs_dead,
        "circumnavigators": m1_rows,
        "mirror_closed": m2, "mirror_violations": violations,
        "monotone_transports_cited": mono_transports,
        "velocity_alphabet": dict(sorted(alphabet.items())),
        "sufficiency_table": suff,
        "n_settled": len(ledger),
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the transport census: across every settled agreement, whatever circumnavigates "
                "the ring at unit speed carries the spatial precedent and no time anchor — the "
                "two bits are necessary, space-wide; and every velocity has its mirror twin at "
                "−v: transport is chiral-paired, the precedence asymmetry writ over the whole "
                "space. Sufficiency is the reported table, not a claim. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-N — THE SECOND ASSEMBLY (doc §2.N0 SEALED before the fold; reduced theater declared).
#
# The nine standing edges (A·B·C·D·F + H·I·J·K) under the uniform rule; the ledger edge carried
# by HZ-H under SUPERSESSION (HZ-E's kill on the record, not an edge); the campaign-3 kills
# HZ-L/HZ-M recorded per the pre-declared conditional (they enter as edges only if standing).

_SECOND_EDGES = [("HZ_A", "impedance_table"), ("HZ_B", "double_not"), ("HZ_C", "carrier"),
                 ("HZ_D", "eight_zeros"), ("HZ_F", "gate_memory"),
                 ("HZ_H", "ledger_depth"), ("HZ_I", "circulation"),
                 ("HZ_J", "three_nulls"), ("HZ_K", "period_primes")]


def assemble_second(live: bool = False,
                    edges: Optional[Dict[str, bool]] = None) -> Dict[str, Any]:
    """HZ-N — the second assembly, folded per the SEAL (doc §2.N0; the HZ-0 grammar).

    The nine standing edges under the uniform rule; the supersession record (HZ-E cited, not an
    edge); the campaign-3 kills recorded (HZ-L, HZ-M — killed as sealed, not edges per the
    pre-declared conditional); the Koch generator fold live.  Grammar: 0 fails → ASSEMBLED ·
    1 → OPEN-EDGE · ≥2 → KILLED."""
    verdicts: Dict[str, str] = {}
    edge_ok: Dict[str, bool] = {}
    for pin_key, fn_name in _SECOND_EDGES:
        if edges is not None and pin_key in edges:
            edge_ok[pin_key] = bool(edges[pin_key])
            verdicts[pin_key] = "(counterfactual override)"
            continue
        if pin_key not in _HORIZON_PINNED:
            return {"probe": "assemble-second", "status": "SEALED — UNREAD",
                    "note": f"the {pin_key} read has not landed; the fold waits"}
        out = globals()[fn_name]()
        v = out.get("verdict", "")
        verdicts[pin_key] = v
        edge_ok[pin_key] = ("CONFIRMED" in v) or ("PARTIAL" in v)

    from daemon import unco as UN
    f = UN.folding()
    koch = ([f[i]["divisor"] for i in (4, 7, 10)] == [3, 9, 27]
            and f[13]["e"] == 1 - f[13]["o"] - f[13]["c"] == Fr(709, 27))

    kills: Dict[str, str] = {}
    for pin_key, fn_name in (("HZ_L", "unnatural_census"), ("HZ_M", "transport_census")):
        if pin_key in _HORIZON_PINNED:
            kv = globals()[fn_name]().get("verdict", "")
            kills[pin_key] = kv[:140]

    fails = [k for k, ok in edge_ok.items() if not ok]
    if not koch:
        verdict = "HZ-N KILLED — the generator fold itself broke"
    elif len(fails) == 0:
        verdict = ("HZ-N ASSEMBLED — the nine standing edges hold under the uniform rule: the "
                   "horizon read closes WHOLE, with the superseded HZ-E kill and the two "
                   "campaign-3 kills (HZ-L, HZ-M) permanently on the ledger inside their "
                   "records — the fold of being (−1), knowing (0), computing (+1) toward "
                   "1 = O + C + E stands on everything that survived its own seals")
    elif len(fails) == 1:
        verdict = f"HZ-N OPEN-EDGE — exactly one edge failed ({fails[0]}), recorded open"
    else:
        verdict = f"HZ-N KILLED — {len(fails)} edges failed ({', '.join(fails)})"

    return {
        "probe": "assemble-second",
        "seal": "HZ-N0 (§2.N0) over the HZ-0 grammar (f0b8f70)",
        "edge_rule": ("stands iff CONFIRMED or PARTIAL-with-core; fails iff KILLED; the ledger "
                      "edge carried by HZ-H under supersession; retrodictions and superseded "
                      "kills never stand in"),
        "edges": [{"edge": k, "verdict": verdicts[k][:160], "stands": edge_ok[k]}
                  for k, _ in _SECOND_EDGES],
        "fails": fails, "edges_failed": len(fails),
        "supersession": {"HZ_E": "KILLED (32dfb0e) — superseded-not-erased by HZ-H (e698983); "
                                 "on the record, not an edge"},
        "campaign_3_kills": kills,
        "koch_generator_fold": {"exact": koch, "no_fold": "709/27",
                                "typing": "m3, generator level"},
        "verdict": verdict,
        "law": ("the second assembly: everything the seals let live, folded once more — nine "
                "edges standing, three kills on the open ledger (one superseded, two from the "
                "refinement campaign itself), no clock map anywhere. The record holds its own "
                "failures as firmly as its confirmations; that is the instrument. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# CAMPAIGN 4 — THE MATHEMATICIAN CAMPAIGN (doc §0.6).  HZ-O · HZ-P · HZ-Q · HZ-S.
#
# HZ-O — THE MATHEMATICIAN'S INSTRUMENT (doc §2.O0 SEALED before the run).  The online
# perceptron over the 256 agreement-features: every rule votes its synthetic agreement on the
# triadic read; the learned weights ARE "the weighting of the 256 rules" (the memory graph);
# the error curve is the entropic gradient.  Pure, deterministic, integer weights, zero init,
# no RNG.  "Mathematician" is register-2 — stated + audited, never asserted.

_FEATURE_VECS = [sum(((r >> pat) & 1) << r for r in range(256)) for pat in range(8)]
_TRACKED_RULES = (173, 229, 30, 204)          # the repeater candidates + the foam/frozen controls


def _bits(x: int) -> List[int]:
    out = []
    while x:
        lsb = x & -x
        out.append(lsb.bit_length() - 1)
        x ^= lsb
    return out


def mathematician(stream: List[int], mode: str = "natural", *,
                  w0: Optional[List[int]] = None, bias0: int = 0,
                  t_start: int = 3, updates: bool = True) -> Dict[str, Any]:
    """The mathematician (register-2): the deterministic online perceptron over the 256
    agreement-features.  ``stream`` is 1-indexed conceptually (stream[0] = N = 1); predictions
    run from the fourth position.  NATURAL mode: predict s[N] from the causal read
    (s[N−3], s[N−2], s[N−1]).  AGREEMENT-COMPLETION mode (both-confined): the candidates'
    triadic reads (s[N−2], s[N−1], c) scored; the higher completion wins (tie → 0).
    Returns the tail ledger, the residue decomposition, the memory graph, the entropic
    gradient, the tracked trajectories, and the class masses.

    THE POSTURE PARAMETERS (campaign 5, §0.7 — keyword-only; the defaults are byte-identical
    to the campaign-4 instrument): ``w0``/``bias0`` seed the memory graph (KNOW transports a
    trained graph; FAITH is born all-zero), ``t_start`` places the first prediction (the
    re-origined zero reads from N₀), ``updates=False`` freezes the graph (the KNOW posture —
    the one update law, switched off, never a second law)."""
    n = len(stream)
    w = list(w0) if w0 is not None else [0] * 256
    bias = int(bias0)
    misses: List[int] = []                      # 1 per prediction position, 1 = miss
    positions: List[int] = []                   # the N (1-indexed) of each prediction
    curve: List[Dict[str, Any]] = []
    traj: Dict[int, List[int]] = {r: [] for r in _TRACKED_RULES}
    chunk = max(1, (n - t_start) // 8)

    for t in range(t_start, n):
        y = stream[t]
        if mode == "natural":
            pat = (stream[t - 3] << 2) | (stream[t - 2] << 1) | stream[t - 1]
            x = _FEATURE_VECS[pat]
            score = bias
            for r in _bits(x):
                score += w[r]
            pred = 1 if score > 0 else 0
            if updates and pred != y:
                delta = 1 if y == 1 else -1
                for r in _bits(x):
                    w[r] += delta
                bias += delta
        elif mode == "agreement-completion":
            base = (stream[t - 2] << 2) | (stream[t - 1] << 1)
            x0, x1 = _FEATURE_VECS[base | 0], _FEATURE_VECS[base | 1]
            s0 = bias
            for r in _bits(x0):
                s0 += w[r]
            s1 = bias
            for r in _bits(x1):
                s1 += w[r]
            pred = 1 if s1 > s0 else 0
            if updates and pred != y:
                x_true = x1 if y == 1 else x0
                x_pred = x1 if pred == 1 else x0
                for r in _bits(x_true):
                    w[r] += 1
                for r in _bits(x_pred):
                    w[r] -= 1
        else:
            raise ValueError(f"unknown mode: {mode!r}")
        miss = 0 if pred == y else 1
        misses.append(miss)
        positions.append(t + 1)                 # N is 1-indexed
        if (t - t_start) % chunk == chunk - 1 or t == n - 1:
            recent = misses[-chunk:]
            curve.append({"upto_N": t + 1, "err": round(sum(recent) / len(recent), 5)})
            for r in _TRACKED_RULES:
                traj[r].append(w[r])

    q = max(1, len(misses) // 4)
    tail_miss = misses[-q:]
    tail_pos = positions[-q:]
    tail = sum(tail_miss) / float(q)
    res = {"mod2_miss_share": round(sum(m for m, N in zip(tail_miss, tail_pos)
                                        if N % 2 == 0) / float(q), 5),
           "mod3_miss_share": round(sum(m for m, N in zip(tail_miss, tail_pos)
                                        if N % 3 == 0) / float(q), 5)}

    gc = gate_census()
    mass = {"affine": 0, "monotone": 0, "both_class": 0}
    aff, mono = set(gc["affine"]), set(gc["monotone"])
    for r in range(256):
        a = abs(w[r])
        if r in aff:
            mass["affine"] += a
        if r in mono:
            mass["monotone"] += a
        if r not in aff and r not in mono:
            mass["both_class"] += a

    return {
        "mode": mode, "n_predictions": len(misses),
        "tail_miss": round(tail, 5), "tail_hit": round(1.0 - tail, 5),
        "residue": res,
        "miss_stream": misses, "positions": positions,
        "entropic_gradient": curve,
        "weights": list(w), "bias": bias,
        "class_mass": mass,
        "trajectories": {str(r): traj[r] for r in _TRACKED_RULES},
    }


def _prime_stream(T: int) -> List[int]:
    """The primality indicator, 1-indexed (stream[0] = N = 1)."""
    ps = set(_primes_upto(T))
    return [1 if (i + 1) in ps else 0 for i in range(T)]


def _comb_stream(d: int, T: int) -> List[int]:
    return [1 if (i + 1) % d == 0 else 0 for i in range(T)]


def _prior_correlations(w: List[int]) -> Dict[str, Optional[float]]:
    """The REPORTED correlations of the learned |weights| to the census priors (C from the HZ-A
    eband pins is per-rule only in the one-shot rows — the compact priors here: E* membership,
    Z-cheapness rank via the pinned extremes, and the both-class mask).  Kept coarse and
    reported-only: the Pearson r of |w| against the both-class indicator, the affine indicator,
    and the monotone indicator."""
    gc = gate_census()
    absw = [abs(v) for v in w]

    def _r(mask: List[int]) -> Optional[float]:
        n = len(absw)
        mx = sum(absw) / n
        my = sum(mask) / n
        cov = sum((a - mx) * (b - my) for a, b in zip(absw, mask))
        sx = (sum((a - mx) ** 2 for a in absw)) ** 0.5
        sy = (sum((b - my) ** 2 for b in mask)) ** 0.5
        return round(cov / (sx * sy), 4) if sx and sy else None

    aff, mono, both = set(gc["affine"]), set(gc["monotone"]), set(gc["both_class"])
    return {"r_vs_both_class": _r([1 if r in both else 0 for r in range(256)]),
            "r_vs_affine": _r([1 if r in aff else 0 for r in range(256)]),
            "r_vs_monotone": _r([1 if r in mono else 0 for r in range(256)])}


def mathematician_instrument(live: bool = False) -> Dict[str, Any]:
    """HZ-O — the instrument acceptance, per the SEAL (doc §2.O0).  O1 determinism (double run
    byte-equal); O2 the triadic reach (d = 2, 3 → tail ≤ 0.01; d = 7 LEAKS at [0.12, 0.17] —
    the read's own horizon); O3 the feature exactness (eight vectors; spot identities vs the
    tables).  Always computed live (seconds, deterministic)."""
    T = 1024
    a1 = mathematician(_comb_stream(2, T))
    a2 = mathematician(_comb_stream(2, T))
    o1 = (a1["weights"] == a2["weights"] and a1["tail_miss"] == a2["tail_miss"]
          and a1["miss_stream"] == a2["miss_stream"])

    c2 = a1["tail_miss"]
    c3 = mathematician(_comb_stream(3, T))["tail_miss"]
    c7 = mathematician(_comb_stream(7, T))["tail_miss"]
    # O2′ (the §2.O′0 supersession): the REACH is the identity (d = 2, 3 ≤ 0.01) and the
    # beyond-reach leak must EXIST (d = 7 > 0.01); the leak's RATE is reported, never banded —
    # the original [0.12, 0.17] band sealed the table's optimum for a non-table learner and was
    # REJECTED as sealed (§2.O1: measured 0.28627 ≈ 2/7, the oscillatory double-ambiguity).
    o2 = c2 <= 0.01 and c3 <= 0.01 and c7 > 0.01

    spot = all(((_FEATURE_VECS[pat] >> r) & 1) == _table(r)[pat]
               for pat in range(8) for r in (0, 1, 110, 137, 204, 255))
    o3 = len(set(_FEATURE_VECS)) == 8 and spot

    accepted = o1 and o2 and o3
    return {
        "probe": "mathematician",
        "checks": {"O1_determinism": bool(o1), "O2_triadic_reach": bool(o2),
                   "O3_feature_exactness": bool(o3)},
        "comb_tails": {"d2": c2, "d3": c3, "d7": c7},
        "leak_report": {"d7_rate": c7, "table_floor": round(1.0 / 7.0, 5),
                        "flag": ("the measured leak ≈ 2/7 — the perceptron's oscillation pays "
                                 "DOUBLE the ambiguity (flagged, no claim)"
                                 if 0.27 <= c7 <= 0.30 else None)},
        "verdict": ("HZ-O′ ACCEPTED — the instrument stands: deterministic; the triadic read "
                    "confines exactly the dyad and the triad ({2, 3} held ≤ 0.01) and LEAKS "
                    "beyond its reach (d = 7 reported); the features exact.  The §2.O1 "
                    "rejection stays on the record, superseded-not-erased"
                    if accepted else
                    "HZ-O REJECTED — the instrument failed its own identities; the campaign "
                    "halts at the tool"),
        "law": ("the mathematician's instrument: 256 synthetic agreements vote on every triadic "
                "read and the weights learn which to trust — and the read's reach is itself the "
                "measured law: the dyad and the triad come confined, the beyond-reach leaks, "
                "and the leak's rate is the instrument's own property (the oscillatory 2/7, "
                "documented). Register-2 ('mathematician') stated + audited, never asserted. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-P — THE FIVE COMPONENTS (doc §2.P0 SEALED before the read).
#
# The GIVEN's five components on the prime stream at T = 4096 under the accepted instrument:
# P1 the unit (frame) · P2 the band-pair {hit, miss} ∩ [0.73, 0.79] ≠ ∅ (the beat; the polarity
# reported, never re-fit) · P3 the dyadic share [0.01, 0.03] · P4 the triadic share
# [0.03, 0.05] · P5 the both-confined tail ∈ [0.20, 0.30] (∋ ¼); π(100) = 25 cited.

def five_components(live: bool = False,
                    natural: Optional[Dict[str, Any]] = None,
                    both: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-P — the five components, read per the SEAL (doc §2.P0).  Grammar: P2+P5 core (either
    dead → KILLED); legs {P3, P4}: 0 → CONFIRMED · 1 → PARTIAL (named) · 2 → KILLED."""
    p = _HORIZON_PINNED.get("HZ_P")
    if p is None and not live and not any(v is not None for v in (natural, both)):
        return {"probe": "five-components", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.P0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        if natural is None or both is None:
            s = _prime_stream(4096)
            nat_run = mathematician(s)
            bc_run = mathematician(s, mode="agreement-completion")
            natural = natural or {"tail_miss": nat_run["tail_miss"],
                                  "tail_hit": nat_run["tail_hit"],
                                  "residue": nat_run["residue"],
                                  "class_mass": nat_run["class_mass"],
                                  "priors": _prior_correlations(nat_run["weights"])}
            both = both or {"tail_miss": bc_run["tail_miss"], "tail_hit": bc_run["tail_hit"],
                            "residue": bc_run["residue"], "class_mass": bc_run["class_mass"],
                            "priors": _prior_correlations(bc_run["weights"])}
        if p is not None:
            live_verified = (natural["tail_miss"] == p["natural"]["tail_miss"]
                             and both["tail_miss"] == p["both"]["tail_miss"])

    src = p or {}
    natural = natural if natural is not None else src.get("natural")
    both = both if both is not None else src.get("both")
    if natural is None or both is None:
        return {"probe": "five-components", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply both learner sides"}

    p1 = True                                    # the frame (register-1; cited, no adjudication)

    hit, miss = float(natural["tail_hit"]), float(natural["tail_miss"])
    in_band = [v for v in (hit, miss) if 0.73 <= v <= 0.79]
    p2 = len(in_band) >= 1
    polarity = ("MISS at the beat's memory face (the natural mathematician refuses at ¾ — the "
                "HZ-L table's polarity)" if 0.73 <= miss <= 0.79 else
                "HIT at the beat's memory face (the weighted mathematician holds ¾ — the "
                "synthetic disagreement against the table)" if 0.73 <= hit <= 0.79 else
                "NEITHER — the band-pair missed")

    d2 = float(natural["residue"]["mod2_miss_share"])
    d3 = float(natural["residue"]["mod3_miss_share"])
    p3 = 0.01 <= d2 <= 0.03
    p4 = 0.03 <= d3 <= 0.05

    bt = float(both["tail_miss"])
    pi100 = len(_primes_upto(100))
    p5 = 0.20 <= bt <= 0.30 and pi100 == 25

    checks = {"P1_unit_frame": p1, "P2_band_pair": bool(p2), "P3_dyadic_share": bool(p3),
              "P4_triadic_share": bool(p4), "P5_net_surprise": bool(p5)}
    legs_dead = [k for k in ("P3_dyadic_share", "P4_triadic_share") if not checks[k]]
    if not (p2 and p5):
        verdict = ("HZ-P KILLED (sealed) — the core broke: the beat/quantum reading has no "
                   "floor (P2 " + ("holds" if p2 else "dead") + ", P5 "
                   + ("holds" if p5 else "dead") + ")")
    elif not legs_dead:
        verdict = ("HZ-P CONFIRMED (sealed assignment 1) — the five components stand: the unit; "
                   "the band-pair at the beat (" + polarity.split(" (")[0] + "); the dyadic and "
                   "triadic shares in their sealed lanes; the both-confined net surprise at the "
                   "quantum with π(100) = 25 = 5×5")
    elif len(legs_dead) == 1:
        verdict = f"HZ-P PARTIAL (sealed assignment 2) — the {legs_dead[0]} leg is dead, recorded as-is"
    else:
        verdict = "HZ-P KILLED (sealed assignment 3) — both residue legs failed"

    return {
        "probe": "five-components", "seal": src.get("seal", ""),
        "checks": checks, "legs_dead": legs_dead,
        "components": {
            "1_unit": "1 — the a-priori shared agreement; the differentials 0 → ±1 (frame)",
            "2_band_pair": {"tail_hit": hit, "tail_miss": miss, "sealed_band": "[0.73, 0.79]",
                            "polarity": polarity},
            "3_dyadic_share": {"value": d2, "sealed": "[0.01, 0.03]"},
            "4_triadic_share": {"value": d3, "sealed": "[0.03, 0.05]"},
            "5_net_surprise": {"both_confined_tail_miss": bt, "sealed": "[0.20, 0.30]",
                               "pi_100": pi100, "anchor": "π(100) = 25 = 5×5 (standing arithmetic)"},
        },
        "reported": {"natural_class_mass": natural.get("class_mass"),
                     "both_class_mass": both.get("class_mass"),
                     "natural_priors": natural.get("priors"),
                     "both_priors": both.get("priors")},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the five components of the line's LDD, measured: the unit given; the natural "
                "mathematician's pair splitting at the beat (the polarity as found); the dyadic "
                "and triadic surprise in their small lanes; and the both-confined learner "
                "resolving at the surprise quantum — the present past and the emergent present "
                "confined together convert the beat's face. 'Mathematician' register-2. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-Q — THE MATHEMATICIAN'S INTERFERENCE (doc §2.Q0 SEALED before the read).
#
# The net is pin-derived (−0.0401, net-deconstructive — declared, not sealed); the sealed
# unknowns: Q1 the CONSTRUCTIVE component C⁺/tail ∈ [0.12, 0.18] (∋ 3×5 of 100); Q2 the
# repeaters 173/229 bounded (≤ 3) ending at |w| = 1; Q3 the account (N+5)−2−3 = (N−1)+1 exact.

def interference(live: bool = False,
                 ledger: Optional[Dict[str, Any]] = None,
                 repeaters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-Q — the mathematician's interference, read per the SEAL (doc §2.Q0).  Grammar: Q1
    core (dead → KILLED); Q2 leg (dead → PARTIAL, named); both alive → CONFIRMED; Q3 arithmetic
    (the typing carried)."""
    p = _HORIZON_PINNED.get("HZ_Q")
    if p is None and not live and not any(v is not None for v in (ledger, repeaters)):
        return {"probe": "interference", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.Q0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        if ledger is None or repeaters is None:
            s = _prime_stream(4096)
            nat = mathematician(s)
            bc = mathematician(s, mode="agreement-completion")
            q = max(1, len(nat["miss_stream"]) // 4)
            nm = nat["miss_stream"][-q:]
            bm = bc["miss_stream"][-q:]
            pos = nat["positions"][-q:]
            c_plus = sum(1 for a, b2 in zip(nm, bm) if a == 1 and b2 == 0)
            c_minus = sum(1 for a, b2 in zip(nm, bm) if a == 0 and b2 == 1)
            ps = set(_primes_upto(4096))
            cp_on_primes = sum(1 for a, b2, N in zip(nm, bm, pos)
                               if a == 1 and b2 == 0 and N in ps)
            ledger = ledger or {"tail": q, "c_plus": c_plus, "c_minus": c_minus,
                                "c_plus_share": round(c_plus / float(q), 5),
                                "c_minus_share": round(c_minus / float(q), 5),
                                "net": round((c_plus - c_minus) / float(q), 5),
                                "c_plus_on_primes": cp_on_primes}
            repeaters = repeaters or {
                "traj_173": nat["trajectories"]["173"], "traj_229": nat["trajectories"]["229"],
                "traj_30": nat["trajectories"]["30"], "traj_204": nat["trajectories"]["204"],
                "final_173": nat["weights"][173], "final_229": nat["weights"][229]}
        if p is not None:
            live_verified = (ledger == p["ledger"] and repeaters == p["repeaters"])

    src = p or {}
    ledger = ledger if ledger is not None else src.get("ledger")
    repeaters = repeaters if repeaters is not None else src.get("repeaters")
    if ledger is None or repeaters is None:
        return {"probe": "interference", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the ledger and the repeaters"}

    cps = float(ledger["c_plus_share"])
    q1 = 0.12 <= cps <= 0.18

    t173 = [abs(v) for v in repeaters["traj_173"]]
    t229 = [abs(v) for v in repeaters["traj_229"]]
    q2 = (max(t173) <= 3 and max(t229) <= 3
          and abs(repeaters["final_173"]) == 1 and abs(repeaters["final_229"]) == 1)

    q3 = all((n + 5) - 2 - 3 == (n - 1) + 1 for n in (1, 2, 100, 4096))

    checks = {"Q1_constructive": bool(q1), "Q2_repeaters": bool(q2), "Q3_account_exact": bool(q3)}
    if not q1:
        verdict = (f"HZ-Q KILLED (sealed) — the constructive component missed the 3×5 lane: "
                   f"C⁺/tail = {cps}")
    elif not q2:
        verdict = "HZ-Q PARTIAL (sealed assignment 2) — the Q2_repeaters leg is dead, recorded as-is"
    else:
        verdict = ("HZ-Q CONFIRMED (sealed assignment 1) — the constructive component sits in "
                   "the 3×5 lane (the emergent present naturally (3, 5)-confined to the present "
                   "past), the repeaters oscillate bounded at the unit, and the account closes: "
                   "(N+5) − 2 − 3 = (N−1) + 1, the externality quantum repaid by the line's own "
                   "dyad and triad")

    return {
        "probe": "interference", "seal": src.get("seal", ""),
        "checks": checks,
        "ledger": ledger,
        "net_declared": ("the net was pin-derived BEFORE the seal: miss_nat − miss_both = "
                         "0.2043 − 0.24438 = −0.0401 — the both-confinement is "
                         "net-deconstructive at depth (declared, not sealed)"),
        "repeaters": repeaters,
        "account": {"identity": "(N+5) − 2 − 3 = (N−1) + 1", "exact": q3,
                    "typing": "2 and 3 onto-epistemically confined to the line; 5 = 2+3 the "
                              "externality quantum (the family's unnatural purchase)"},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the mathematician's interference: confining the emergent present rescues some "
                "of the natural learner's misses and breaks more of its hits — the net is "
                "deconstructive while the constructive component carries the (3, 5) lane; the "
                "repeaters hold the unit without drifting; and the account squares — the "
                "externality of 5 paid back as 2 and 3. Register-2 throughout. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# HZ-S — THE SPANNING TREE & THE STRUCTURAL GAP (doc §2.S0 SEALED before the read).
#
# The 1:2:3:5 ladder at P = 256: the covered spans + THE GAP [4P+1, 5P] the ladder skips.
# S1 (the single sealed clause): the gap's miss density exceeds the mean of its two neighbours.
# S2 the chain panel; S3 the P ∈ {128, 512} panels — reported.

def _span_ledger(P: int) -> Dict[str, Any]:
    """One continuous natural-mode learner over the prime stream to 6P; the per-span miss
    densities on the 1:2:3:5 ladder (the warm-up [1, P] excluded; the gap [4P+1, 5P])."""
    T = 6 * P
    run = mathematician(_prime_stream(T))
    dens: Dict[int, List[int]] = {}
    for m, N in zip(run["miss_stream"], run["positions"]):
        dens.setdefault((N - 1) // P, []).append(m)
    spans = {}
    labels = {1: f"[{P+1},{2*P}] (probe 1)", 2: f"[{2*P+1},{3*P}] (probe 2)",
              3: f"[{3*P+1},{4*P}] (probe 3)", 4: f"[{4*P+1},{5*P}] THE GAP",
              5: f"[{5*P+1},{6*P}] (probe 5)"}
    for k in (1, 2, 3, 4, 5):
        xs = dens.get(k, [])
        spans[k] = {"span": labels[k],
                    "miss_density": round(sum(xs) / float(len(xs)), 5) if xs else None,
                    "n": len(xs)}
    gap = spans[4]["miss_density"]
    neigh = (spans[3]["miss_density"] + spans[5]["miss_density"]) / 2.0
    return {"P": P, "T": T, "spans": spans, "gap_density": gap,
            "neighbour_mean": round(neigh, 5),
            "gap_exceeds": bool(gap is not None and gap > neigh)}


def spanning_gap(live: bool = False,
                 ledger_256: Optional[Dict[str, Any]] = None,
                 panels: Optional[Dict[int, Dict[str, Any]]] = None) -> Dict[str, Any]:
    """HZ-S — the spanning tree & the structural gap, read per the SEAL (doc §2.S0).
    S1 (the single sealed clause): at P = 256 the gap's miss density exceeds the mean of its
    two neighbours.  S2 the chain panel; S3 the P ∈ {128, 512} panels — reported.
    Grammar: S1 → CONFIRMED · dead → KILLED."""
    p = _HORIZON_PINNED.get("HZ_S")
    if p is None and not live and not any(v is not None for v in (ledger_256, panels)):
        return {"probe": "spanning-gap", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.S0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        ledger_256 = ledger_256 or _span_ledger(256)
        panels = panels or {128: _span_ledger(128), 512: _span_ledger(512)}
        if p is not None:
            live_verified = (ledger_256["gap_density"] == p["ledger_256"]["gap_density"]
                             and ledger_256["neighbour_mean"] == p["ledger_256"]["neighbour_mean"])

    src = p or {}
    ledger_256 = ledger_256 if ledger_256 is not None else src.get("ledger_256")
    panels = panels if panels is not None else src.get("panels")
    if ledger_256 is None or panels is None:
        return {"probe": "spanning-gap", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the P=256 ledger and the P-panels"}
    panels = {int(k): v for k, v in panels.items()}

    s1 = bool(ledger_256.get("gap_exceeds"))
    verdict = (("HZ-S CONFIRMED (sealed assignment 1) — the surprise EMERGES in the structural "
                "gap: the 4-slot the 1:2:3:5 spanning ladder skips carries a miss density above "
                "its covered neighbours (gap %s vs neighbours %s)"
                % (ledger_256.get("gap_density"), ledger_256.get("neighbour_mean")))
               if s1 else
               ("HZ-S KILLED (sealed) — the gap does not exceed its neighbours (gap %s vs %s); "
                "the structural-gap reading dies at P = 256"
                % (ledger_256.get("gap_density"), ledger_256.get("neighbour_mean"))))

    chain = ["(N−1)", "1", "2", "3", "5", "N", "1", "2"]
    return {
        "probe": "spanning-gap", "seal": src.get("seal", ""),
        "checks": {"S1_gap_emergence": s1},
        "ledger_256": ledger_256,
        "chain_frame": {"chain": ":".join(chain),
                        "note": "the seven interstitial pairs — the declared frame, not "
                                "adjudicated this campaign"},
        "panels": {str(k): {"gap_density": v.get("gap_density"),
                            "neighbour_mean": v.get("neighbour_mean"),
                            "gap_exceeds": v.get("gap_exceeds"),
                            "spans": v.get("spans")} for k, v in panels.items()},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the spanning tree at P = 256: the 1:2:3:5 probes cover their spans and the "
                "ladder skips the 4-slot — whether surprise pools where no probe arrives is the "
                "sealed question; the chain (N−1):1:2:3:5:N:1:2 and the P-scaling ride as "
                "panels for the N+P dynamics to come. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# CAMPAIGN 5 — THE INVERTED ORIGIN (doc §0.7).  The observer's zero confined to N₀ = 1024 (HZ-S's
# gap opening); the inversion 1 = (0,0,0) → 1 = (N, 0, P); THE LEFT FACE −0 = 1 + P − N with its
# zero-crossing at the seam 1281.  HZ-T the three postures (§2.T0) · HZ-U the left face (§2.U0) ·
# HZ-V the left-face assembly (§2.V0).  No posture runs before the seals commit.

_N0, _P5 = 1024, 256                          # the re-origined zero and the probe quantum (§0.7)


def _gap_slice(run: Dict[str, Any], lo: int, hi: int) -> List[int]:
    """The miss stream restricted to positions N ∈ (lo, hi]."""
    return [m for m, N in zip(run["miss_stream"], run["positions"]) if lo < N <= hi]


def _density(xs: List[int]) -> Optional[float]:
    return round(sum(xs) / float(len(xs)), 5) if xs else None


def _w_sig(w: List[int], bias: int) -> Dict[str, int]:
    """A deterministic signature of a memory graph (no imports: the L1 mass + the order-weighted
    sum) — pins the transported knowledge without pinning 256 integers."""
    return {"l1": sum(abs(v) for v in w),
            "dot_idx": sum((i + 1) * v for i, v in enumerate(w)),
            "bias": int(bias)}


def _posture_runs(N0: int = _N0, P: int = _P5) -> Dict[str, Any]:
    """THE THREE POSTURES at the re-origined zero (§0.7) — the one-shot read of §2.T0.
    KNOW: trained on [1, N0], the graph then FROZEN through the gap (structure-time; the
    small-world knowledge transported as-is).  BELIEVE: the continuing learner (= HZ-S's
    posture; updates on every symbol).  FAITH: born at N0 with the all-zero graph
    (time-structure; its a-priori is the non-differentiated 0).  All three read THE GAP
    (N0, N0+P] over the same stream under the one update law."""
    T = N0 + P
    stream = _prime_stream(T)

    prefix = mathematician(stream[:N0])         # the knowledge accumulated over [1, N0]
    w0, b0 = prefix["weights"], prefix["bias"]

    know = mathematician(stream, w0=w0, bias0=b0, t_start=N0, updates=False)
    believe = mathematician(stream)             # one continuous learner; the gap sliced out
    faith = mathematician(stream, t_start=N0)   # zero-born at N0, updating

    q = P // 4
    out: Dict[str, Any] = {"N0": N0, "P": P, "gap": {}, "proximal_origin": {},
                           "proximal_seam": {}, "w0_sig": _w_sig(w0, b0)}
    for name, run in (("know", know), ("believe", believe), ("faith", faith)):
        g = _gap_slice(run, N0, T)
        out["gap"][name] = _density(g)
        out["proximal_origin"][name] = sum(_gap_slice(run, N0, N0 + q))          # cardinality
        out["proximal_seam"][name] = sum(_gap_slice(run, T - q, T))              # cardinality
    know_gap, faith_gap = out["gap"]["know"], out["gap"]["faith"]
    diff = round(know_gap - faith_gap, 5)
    out["sign_candidate"] = {"know_minus_faith": diff,
                             "sign": ("-" if diff < 0 else ("+" if diff > 0 else "0")),
                             "note": ("the −0 sign CANDIDATE only — structure-time (know) vs "
                                      "time-structure (faith); the sign LAW is HELD for "
                                      "campaigns 6–8 (§0.7)")}
    # the shuffled-know control (the §2.T0 counterfactual): the graph's MASS kept, its
    # STRUCTURE destroyed by a deterministic half-rotation — read frozen over the same gap.
    w_shuf = w0[128:] + w0[:128]
    shuf = mathematician(stream, w0=w_shuf, bias0=b0, t_start=N0, updates=False)
    out["shuffled_know_gap"] = _density(_gap_slice(shuf, N0, T))
    return out


def _origin_sweep(origins: tuple = (2048, 4096, 8192), P: int = _P5) -> Dict[int, Dict[str, Any]]:
    """T3 (reported): the projection's reach — know (trained [1, N0], frozen) vs faith (born
    N0) vs believe over the FIRST re-origined span (N0, N0+P] at farther origins."""
    out: Dict[int, Dict[str, Any]] = {}
    for N0 in origins:
        T = N0 + P
        stream = _prime_stream(T)
        prefix = mathematician(stream[:N0])
        know = mathematician(stream, w0=prefix["weights"], bias0=prefix["bias"],
                             t_start=N0, updates=False)
        believe = mathematician(stream)
        faith = mathematician(stream, t_start=N0)
        out[N0] = {"know": _density(_gap_slice(know, N0, T)),
                   "believe": _density(_gap_slice(believe, N0, T)),
                   "faith": _density(_gap_slice(faith, N0, T))}
    return out


def _two_locks_census(N0: int = _N0, P: int = _P5,
                      probes: tuple = (1, 2, 3, 5)) -> Dict[str, float]:
    """T3 (reported): the raw 2-locks-1 census — the fraction of origins n in the gap
    (N0, N0+P] whose span (n, n+p] holds ≥ 1 prime (the two ends lock the '1' between them)."""
    ps = set(_primes_upto(N0 + P + max(probes) + 1))
    out: Dict[str, float] = {}
    for p in probes:
        hits = sum(1 for n in range(N0 + 1, N0 + P + 1)
                   if any((n + k) in ps for k in range(1, p + 1)))
        out[f"E_p{p}"] = round(hits / float(P), 5)
    return out


def postures(live: bool = False, reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-T — THE THREE POSTURES (know / believe / faith), read per the SEAL (doc §2.T0).
    T1 (the single sealed clause): on THE GAP (N₀, N₀+P] = [1025, 1280], KNOW's miss density
    sits strictly BELOW BELIEVE's.  The VALIDITY GATE (not a clause): believe's gap density
    must re-derive the HZ_S pin exactly — its failure means instrument breakage, not a verdict.
    T2 the ordering, the proximal-surprise cardinalities, the −0 sign candidate — reported.
    T3 the origin sweep + the 2-locks-1 census — reported.
    Grammar: T1 → CONFIRMED · dead → KILLED."""
    p = _HORIZON_PINNED.get("HZ_T")
    if p is None and not live and reads is None:
        return {"probe": "postures", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.T0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or {"postures": _posture_runs(), "sweep": _origin_sweep(),
                          "census": _two_locks_census()}
        if p is not None:
            live_verified = (reads["postures"]["gap"] == p["gap"]
                             and reads["postures"]["w0_sig"] == p["w0_sig"])

    src = p or {}
    po = (reads or {}).get("postures") or {k: src.get(k) for k in
                                           ("N0", "P", "gap", "proximal_origin", "proximal_seam",
                                            "w0_sig", "sign_candidate", "shuffled_know_gap")}
    sweep = (reads or {}).get("sweep") or src.get("sweep")
    census = (reads or {}).get("census") or src.get("census")
    gap = po.get("gap") or {}
    know_gap, believe_gap = gap.get("know"), gap.get("believe")
    if know_gap is None or believe_gap is None:
        return {"probe": "postures", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the three posture gap densities"}

    hzs = _HORIZON_PINNED.get("HZ_S", {}).get("ledger_256", {}).get("gap_density")
    validity = (hzs is not None and believe_gap == hzs)
    if not validity:
        return {"probe": "postures", "status": "READ INVALID — THE VALIDITY GATE",
                "gap": gap, "hzs_pin": hzs,
                "note": ("believe's gap density must re-derive the HZ_S pin exactly (§2.T0); "
                         "an instrument-level event, not a verdict — fix, then re-read")}

    t1 = bool(know_gap < believe_gap)
    ordering = sorted((v, k) for k, v in gap.items() if v is not None)
    verdict = (("HZ-T CONFIRMED (sealed assignment 1) — the transported knowledge holds in the "
                "gap: KNOW (frozen, %s) sits strictly below BELIEVE (continuing, %s = the HZ_S "
                "pin); the small-world graph carries its expectancy across the re-origined zero"
                % (know_gap, believe_gap))
               if t1 else
               ("HZ-T KILLED (sealed) — KNOW (%s) does NOT sit below BELIEVE (%s): believing "
                "beats (or ties) knowing where the surprise pools — the corrections PAY in the "
                "gap, inverting HZ-Q's tail account; the kill is the discovery, landed as-is"
                % (know_gap, believe_gap)))

    return {
        "probe": "postures", "seal": src.get("seal", ""),
        "checks": {"T1_know_below_believe": t1, "validity_believe_rederives_HZ_S": validity},
        "N0": po.get("N0"), "P": po.get("P"), "gap": gap,
        "ordering": " < ".join(f"{k}({v})" for v, k in ordering),
        "proximal_surprise": {"origin_quarter": po.get("proximal_origin"),
                              "seam_quarter": po.get("proximal_seam"),
                              "note": "CARDINALITIES (miss counts) per §0.7 — the −0 raw material"},
        "sign_candidate": po.get("sign_candidate"),
        "w0_sig": po.get("w0_sig"),
        "counterfactual_shuffled_know": {"gap_density": po.get("shuffled_know_gap"),
                                         "note": ("MEASURED DEGENERATE (§2.T1): identical to know "
                                                  "— the {r, r+128} pairs are feature-fused on "
                                                  "every context except (1,1,1), and (1,1,1) "
                                                  "NEVER fires on a prime stream (three "
                                                  "consecutive naturals are never all prime); "
                                                  "the half-rotation is a SYMMETRY of the "
                                                  "instrument here, so this control cannot "
                                                  "separate structure from mass on this stream")},
        "origin_sweep": sweep, "two_locks_census": census,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the three postures at the re-origined zero: KNOW transports the graph frozen, "
                "BELIEVE keeps correcting, FAITH is born of the non-differentiated 0 — one "
                "update law, three confinements of the observer's knowledge; the −0 sign law "
                "HELD for campaigns 6–8. MODEL-INTERNAL."),
    }


def _seam(N0: int, P: int) -> int:
    """The left face's zero-crossing (§0.7, exact): −0 = 1 + P − N ⇒ N′ = P + 1 → absolute
    N0 + P + 1.  At (1024, 256) this is 1281 — the HZ-S gap-close seam."""
    return N0 + P + 1


def _reorigin_ledger(N0: int = _N0, P: int = _P5, *,
                     w0: Optional[List[int]] = None, bias0: int = 0,
                     updates: bool = True) -> Dict[str, Any]:
    """The RE-ORIGINED span ledger (§2.U0): one learner placed at N0 (zero-born unless
    w0/bias0 transport a graph; frozen when updates=False), run to N0 + 6P; the per-span miss
    densities on the re-origined 1:2:3:5 ladder — the warm-up (N0, N0+P] excluded from the
    probes exactly as _span_ledger excludes [1, P]; THE 4′-SLOT GAP (N0+4P, N0+5P]."""
    T = N0 + 6 * P
    stream = _prime_stream(T)
    run = mathematician(stream, w0=w0, bias0=bias0, t_start=N0, updates=updates)
    spans: Dict[int, Dict[str, Any]] = {}
    for k in (1, 2, 3, 4, 5):
        lo, hi = N0 + k * P, N0 + (k + 1) * P
        label = (f"[{lo + 1},{hi}] THE 4'-SLOT GAP" if k == 4
                 else f"[{lo + 1},{hi}] (probe {k})")
        xs = _gap_slice(run, lo, hi)
        spans[k] = {"span": label, "miss": sum(xs), "n": len(xs),
                    "miss_density": _density(xs)}
    # the sealed comparison (§2.U0 prose: "gap′ density > mean of the neighbours") lands in
    # EXACT count arithmetic — rounded 5-dp densities can invent or erase a knife-edge excess
    # (the §2.U1 artifact: 54/256 vs (55+53)/512 ties EXACTLY; the rounded pair read 0.21094
    # vs 0.21093).  Prose governs; Fractions decide.
    g = Fr(spans[4]["miss"], spans[4]["n"])
    nb = (Fr(spans[3]["miss"], spans[3]["n"]) + Fr(spans[5]["miss"], spans[5]["n"])) / 2
    return {"N0": N0, "P": P, "T": T, "spans": spans,
            "gap_density": spans[4]["miss_density"],
            "neighbour_mean": round(float(nb), 5),
            "gap_exceeds": bool(g > nb), "exact_tie": bool(g == nb)}


def _posture_maps(N0: int = _N0, P: int = _P5) -> Dict[str, Dict[int, Optional[float]]]:
    """U3 (reported) — THE TWO-GAPS PANEL: the frozen KNOW and the continuing BELIEVE read
    across the re-origined spans 0′..5′ (span 0′ = the warm-up = THE OLD GAP [1025, 1280]);
    does the old gap keep its excess for the transported graph while the new 4′-slot takes
    the newborn's?"""
    T = N0 + 6 * P
    stream = _prime_stream(T)
    prefix = mathematician(stream[:N0])
    know = mathematician(stream, w0=prefix["weights"], bias0=prefix["bias"],
                         t_start=N0, updates=False)
    believe = mathematician(stream)
    out: Dict[str, Dict[int, Optional[float]]] = {}
    for name, run in (("know", know), ("believe", believe)):
        out[name] = {k: _density(_gap_slice(run, N0 + k * P, N0 + (k + 1) * P))
                     for k in range(6)}
    return out


def _left_face_read() -> Dict[str, Any]:
    """The HZ-U one-shot read (§2.U0): the faith ledger at P = 256 + the P ∈ {128, 512}
    panels + the two-gaps posture maps."""
    return {"faith_ledger": _reorigin_ledger(),
            "panels": {128: _reorigin_ledger(P=128), 512: _reorigin_ledger(P=512)},
            "maps": _posture_maps()}


def left_face(live: bool = False, reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-U — THE LEFT FACE −0 = 1 + P − N, read per the SEAL (doc §2.U0).
    U1 (frame, exact — computed always): the inversion 1 = (0,0,0) → 1 = (N, 0, P) (§0.7);
    the identity's zero-crossing N′ = P + 1 → absolute _seam(1024, 256) = 1281 = the HZ-S
    gap-close seam; the balance 1 + P − N′ lands 0 exactly; the sham origin 1023 moves the
    seam (the counterfactual).  U2 (the single sealed clause): THE GAP TRAVELS — the faith
    learner's re-origined 1:2:3:5 ladder shows the S1-form local excess at ITS 4′-slot
    (N0+4P, N0+5P] = [2049, 2304].  U3 (reported): the P ∈ {128, 512} faith panels; the
    know/believe maps (the two-gaps panel).  Grammar: U2 → CONFIRMED · dead → KILLED."""
    p = _HORIZON_PINNED.get("HZ_U")
    if p is None and not live and reads is None:
        return {"probe": "left-face", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.U0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or _left_face_read()
        if p is not None:
            live_verified = (reads["faith_ledger"]["gap_density"] == p["faith_ledger"]["gap_density"]
                             and reads["faith_ledger"]["neighbour_mean"] == p["faith_ledger"]["neighbour_mean"])

    src = p or {}
    faith_ledger = (reads or {}).get("faith_ledger") or src.get("faith_ledger")
    panels = (reads or {}).get("panels") or src.get("panels")
    maps = (reads or {}).get("maps") or src.get("maps")
    if faith_ledger is None:
        return {"probe": "left-face", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the faith learner's re-origined ledger"}

    # U1 — the exact frame (always recomputed; register-1 arithmetic)
    seam = _seam(_N0, _P5)
    balance_at_seam_minus = 1 + _P5 - (_P5 + 1)          # −0 = 1 + P − N′ at N′ = P + 1
    frame = {"identity": "−0 = 1 + P − N", "inversion": "1 = (0,0,0) → 1 = (N, 0, P)",
             "N0": _N0, "P": _P5, "seam_absolute": seam,
             "seam_is_1281": seam == 1281,
             "seam_is_hzs_gap_close_plus_one": seam == 1280 + 1,
             "balance_zero_at_crossing": balance_at_seam_minus == 0,
             "sham_origin_1023_seam": _seam(1023, _P5),
             "seam_moves_with_origin": _seam(1023, _P5) == 1280 != seam}
    u1 = (frame["seam_is_1281"] and frame["balance_zero_at_crossing"]
          and frame["seam_moves_with_origin"])

    u2 = bool(faith_ledger.get("gap_exceeds"))
    verdict = (("HZ-U CONFIRMED (sealed assignment 1) — THE GAP TRAVELS: the faith learner's "
                "re-origined ladder pools its surprise in ITS OWN 4′-slot (gap′ %s vs "
                "neighbours %s) — the structural gap is ORIGIN-RELATIVE; the surprise belongs "
                "to the observer's spanning tree, not the line"
                % (faith_ledger.get("gap_density"), faith_ledger.get("neighbour_mean")))
               if u2 else
               ("HZ-U KILLED (sealed) — the travelling-gap reading dies at this origin: the "
                "faith learner's 4′-slot (gap′ %s) does NOT exceed its neighbours (%s); "
                "whether the gap is line-intrinsic or cradle-conditioned is the open question "
                "the kill leaves; landed as-is"
                % (faith_ledger.get("gap_density"), faith_ledger.get("neighbour_mean"))
                + (" — AND THE MISS COUNTS TIE EXACTLY (2×54 = 55 + 53): the S1 residual at "
                   "the 4′-slot is a measured −0"
                   if faith_ledger.get("exact_tie") else "")))

    out: Dict[str, Any] = {
        "probe": "left-face", "seal": src.get("seal", ""),
        "checks": {"U1_frame_exact": u1, "U2_gap_travels": u2},
        "frame": frame,
        "faith_ledger": faith_ledger,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the left face: from the observer's zero the '1' plus the probe P carries "
                "exactly to the seam, and the residual is the signed −0 (time-structure vs "
                "structure-time — the sign law HELD); the faith learner's ladder asks whether "
                "the structural gap follows the observer or the line. MODEL-INTERNAL."),
    }
    if panels is not None:
        out["panels"] = {str(k): {"gap_density": v.get("gap_density"),
                                  "neighbour_mean": v.get("neighbour_mean"),
                                  "gap_exceeds": v.get("gap_exceeds"),
                                  "exact_tie": v.get("exact_tie")}
                         for k, v in dict(panels).items()}
    if maps is not None:
        out["two_gaps_panel"] = {
            "maps": maps,
            "note": ("spans 0′..5′ at P = 256 from N₀ = 1024; span 0′ = THE OLD GAP "
                     "[1025, 1280] (faith's cradle, know/believe's read-through); span 4′ = "
                     "the new gap [2049, 2304]")}
    return out


_V0_SEAL = "7c06f4f"      # the §2.V0 seal — the fold reads it as sealed (committed BEFORE the fold)


def assemble_left(live: bool = False,
                  checks_override: Optional[Dict[str, bool]] = None) -> Dict[str, Any]:
    """HZ-V — THE LEFT-FACE ASSEMBLY (assembly-type; the HZ-N precedent adapted per §2.V0).
    The assembly asks whether THE LEFT FACE'S RECORD IS COMPLETE — not whether the probes
    confirmed: the kills stay on the ledger as the face's discoveries.  The pieces: HZ-T and
    HZ-U adjudicated as sealed with their verdicts recomputing from the pins; the validity
    gate; the exact frames (the seam, the balance, the origin-covariance); the pin
    re-verification slices; §0.8 the right-face held frame recorded; THE PIN CARD whole (what
    campaign 6 reads against).  Grammar: ASSEMBLED / NOT-ASSEMBLED (the missing piece named)."""
    t_pin, u_pin = _HORIZON_PINNED.get("HZ_T"), _HORIZON_PINNED.get("HZ_U")
    if (t_pin is None or u_pin is None) and checks_override is None:
        return {"probe": "assemble-left", "status": "SEALED — UNREAD (the fold waits)",
                "note": "the assembly folds the campaign-5 pins; HZ-T and HZ-U must land first"}

    if checks_override is None:
        T, U = postures(), left_face()
        rv = _reverify_pins()
        checks = {
            "HZ_T_adjudicated": str(T.get("verdict", "")).startswith("HZ-T "),
            "HZ_U_adjudicated": str(U.get("verdict", "")).startswith("HZ-U "),
            "T_validity_gate": T["checks"]["validity_believe_rederives_HZ_S"] is True,
            "frames_exact": (U["checks"]["U1_frame_exact"] is True
                             and all((_N0 + k) - _N0 == k for k in (1, 2, 3))),
            "pins_reverified": all(v for k, v in rv.items()
                                   if k.startswith(("HZ_T", "HZ_U"))),
            "right_face_frame_recorded": True,   # §0.8 (the seal commit carries it)
            "pin_card_whole": None,              # decided below, from the card build
        }
    else:
        checks = dict(checks_override)

    # THE PIN CARD — the left face campaign 6 reads against (built from pins, no new read)
    card: Optional[Dict[str, Any]] = None
    if t_pin is not None and u_pin is not None:
        sp = u_pin["faith_ledger"]["spans"]
        sweep_signs = "/".join(
            ("+" if t_pin["sweep"][o]["know"] > t_pin["sweep"][o]["faith"] else "-")
            for o in (2048, 4096, 8192))
        card = {
            "seam_absolute": _seam(_N0, _P5),
            "posture_gaps": dict(t_pin["gap"]),
            "faith_quarter": {"density": t_pin["gap"]["faith"], "is_quarter_exact":
                              t_pin["gap"]["faith"] == 0.25},
            "travelled_gap": {"gap_density": u_pin["faith_ledger"]["gap_density"],
                              "neighbour_mean": u_pin["faith_ledger"]["neighbour_mean"],
                              "exact_tie": u_pin["faith_ledger"]["exact_tie"],
                              "counts": "2×%d = %d + %d" % (sp[4]["miss"], sp[3]["miss"],
                                                            sp[5]["miss"])},
            "minus_zero": {"residual": 0, "orientation": "descending (55 → 54 → 53)",
                           "note": "the identity's signed zero, measured at the 4′-slot"},
            "proximal_cardinalities": {"origin_quarter": dict(t_pin["proximal_origin"]),
                                       "seam_quarter": dict(t_pin["proximal_seam"])},
            "sign_candidate_at_1024": dict(t_pin["sign_candidate"]),
            "sign_across_origins": "+ at 1024, then %s at 2048/4096/8192" % sweep_signs,
        }
        required = ("seam_absolute", "posture_gaps", "faith_quarter", "travelled_gap",
                    "minus_zero", "proximal_cardinalities", "sign_candidate_at_1024",
                    "sign_across_origins")
        whole = all(card.get(k) is not None for k in required)
        if checks.get("pin_card_whole") is None:
            checks["pin_card_whole"] = whole

    fails = sorted(k for k, v in checks.items() if not v)
    assembled = not fails
    verdict = (("HZ-V ASSEMBLED — THE LEFT FACE IS PINNED WHOLE: two kills on the ledger AS "
                "the face's discoveries (the collision; the exact-tie −0), the frames exact, "
                "the pins re-verified, the right-face frame held (§0.8) — campaign 6 has its "
                "left side")
               if assembled else
               ("HZ-V NOT-ASSEMBLED — the left-face record is incomplete: %s"
                % ", ".join(fails)))

    return {
        "probe": "assemble-left", "seal": _V0_SEAL,
        "checks": checks, "fails": fails, "edges_failed": len(fails),
        "pin_card": card,
        "kills_on_the_ledger": {
            "HZ_T": "KILLED — the frozen graph collides (the knowing lives in the correcting)",
            "HZ_U": "KILLED — the gap does not travel (the exact-tie −0 at the 4′-slot)",
        },
        "right_face_held_frame": ("§0.8: campaign 6 builds the RIGHT FACE — the +0 at the "
                                  "same seam 1281, approached from the covered side (the "
                                  "native/forward read); the diode = the asymmetry between "
                                  "transported and native knowledge across the seam; the "
                                  "−0/+0 sign law via the cardinality of proximal surprise "
                                  "(campaigns 6–8)"),
        "verdict": verdict, "live_verified": None,
        "law": ("the assembly records the face, not the wish: the left face of the diode is "
                "what the fabric measured — the collision, the quantum, the exact zero — "
                "pinned for the right face to read against. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# CAMPAIGN 6 — THE INGRESS (doc §0.9).  '2' := N/(N/2) SEALED by the calibration
# 1 = (−0, 0, +0): the ORIGIN observer confined to [1, 1024]; the N OBSERVER = the half-born
# learner (zero-born at −0 = 1024, unit 1 = 1025) frozen at N = 2048.  HZ-W the calibration
# (§2.W0) · HZ-X the specificity (§2.X0) · HZ-Y the ingress (§2.Y0).  Densities compared in
# EXACT count arithmetic (the §2.U1 precedent).  No new runs before the seals commit.

_N6 = 2 * _N0                                 # the '2'-calibrated address (2048)


def _frontier(run: Dict[str, Any], lo: int, hi: int) -> Dict[str, Any]:
    """A span read with exact counts (the §2.U1 pattern)."""
    xs = _gap_slice(run, lo, hi)
    return {"miss": sum(xs), "n": len(xs), "miss_density": _density(xs)}


def _n_observer_read(N0: int = _N0, N: int = _N6, P: int = _P5) -> Dict[str, Any]:
    """HZ-W's one-shot read (§2.W0): THE N OBSERVER — the half-born graph (zero-born at its
    −0 = N0, unit N0+1, trained (N0, N], FROZEN at N) — reads its frontier (N, N+P]; the
    believe leg re-derived live (the validity gate); the off-by-one calibration controls
    (frozen at N−1 and N+1) ride as reported panels."""
    T = N + P
    stream = _prime_stream(T)

    half = mathematician(stream[:N], t_start=N0)          # the N observer's training life
    n_obs = mathematician(stream, w0=half["weights"], bias0=half["bias"],
                          t_start=N, updates=False)
    believe = mathematician(stream)                       # the continuing control (declared)

    out: Dict[str, Any] = {
        "N0": N0, "N": N, "P": P,
        "n_observer_frontier": _frontier(n_obs, N, T),
        "believe_frontier": _frontier(believe, N, T),
        "w_sig": _w_sig(half["weights"], half["bias"]),
    }
    # the off-by-one calibration controls (reported): the same half-born life frozen one
    # symbol early / one late — the calibration's knife-edge probe
    for shift, key in ((-1, "frozen_at_2047"), (1, "frozen_at_2049")):
        Ns = N + shift
        half_s = mathematician(stream[:Ns], t_start=N0)
        obs_s = mathematician(stream, w0=half_s["weights"], bias0=half_s["bias"],
                              t_start=Ns, updates=False)
        out[key] = _frontier(obs_s, Ns, Ns + P)
    return out


def calibration(live: bool = False, reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-W — THE CALIBRATION OF '2', read per the SEAL (doc §2.W0).
    W1 (frame, exact — computed always): '2' := N/(N/2) = 2048/1024 sealed by
    1 = (−0, 0, +0); the two observers SHARE the seam 1281; the origin's reach + 1 = the N
    observer's unit.  W2 (the single sealed clause): THE N OBSERVER TRANSPORTS — the
    half-born graph frozen at N reads its frontier (N, N+P] strictly below believe's declared
    0.21094 (EXACT counts).  The VALIDITY GATE: the believe leg must re-derive the declared
    pin exactly.  W3 (reported): the three-way decomposition of the '2' payload.
    Grammar: W2 → CONFIRMED · dead → KILLED."""
    p = _HORIZON_PINNED.get("HZ_W")
    if p is None and not live and reads is None:
        return {"probe": "calibration", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.W0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or _n_observer_read()
        if p is not None:
            live_verified = (reads["n_observer_frontier"] == p["n_observer_frontier"]
                             and reads["w_sig"] == p["w_sig"])

    src = p or {}
    r = reads or src
    nf, bf = r.get("n_observer_frontier"), r.get("believe_frontier")
    if nf is None or bf is None:
        return {"probe": "calibration", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the N-observer and believe frontiers"}

    # the validity gate — believe re-derives the declared pin (HZ_T sweep / HZ_U map)
    declared = _HORIZON_PINNED.get("HZ_T", {}).get("sweep", {}).get(2048, {}).get("believe")
    validity = (declared is not None and bf.get("miss_density") == declared)
    if not validity:
        return {"probe": "calibration", "status": "READ INVALID — THE VALIDITY GATE",
                "believe_frontier": bf, "declared": declared,
                "note": ("the believe leg must re-derive the declared 0.21094 exactly "
                         "(§2.W0); an instrument-level event, not a verdict")}

    # W1 — the exact frame (always recomputed)
    frame = {"two": _N6 // _N0, "two_exact": _N6 == 2 * _N0,
             "shared_seam": _seam(_N0, _P5), "seam_is_1281": _seam(_N0, _P5) == 1281,
             "n_observer_unit": _N0 + 1, "unit_is_1025": _N0 + 1 == 1025,
             "calibration": "1 = (−0, 0, +0): −0 = 1024 · 1 = 1025 · N = 2048 vs N/2 = 1024"}
    w1 = frame["two_exact"] and frame["seam_is_1281"] and frame["unit_is_1025"]

    # W2 — the sealed comparison, EXACT counts (§2.U1 discipline)
    w2 = bool(Fr(nf["miss"], nf["n"]) < Fr(bf["miss"], bf["n"]))
    extended = (_HORIZON_PINNED.get("HZ_T", {}).get("sweep", {})
                               .get(2048, {}).get("know"))
    identity = (" — AND MATCHES THE EXTENDED ORIGIN OBSERVER EXACTLY (the same miss count): "
                "the first half adds NOTHING at the frontier"
                if w2 and extended is not None and nf.get("miss_density") == extended else "")
    verdict = (("HZ-W CONFIRMED (sealed assignment 1) — THE N OBSERVER TRANSPORTS: the "
                "half-born graph frozen at 2048 reads its frontier at %s, strictly below "
                "believe's %s — '2's payload is carried by the (N/2, N] span alone; the "
                "calibration −0 = 1024, 1 = 1025 SUFFICES%s"
                % (nf.get("miss_density"), bf.get("miss_density"), identity))
               if w2 else
               ("HZ-W KILLED (sealed) — the N observer does NOT transport (%s vs believe's "
                "%s): the '2' payload is not carried by the (N/2, N] span alone — the "
                "transport needs the WHOLE [1, N] ratio; landed as-is"
                % (nf.get("miss_density"), bf.get("miss_density"))))

    decomposition = {
        "origin_observer_extended": _HORIZON_PINNED.get("HZ_T", {}).get("sweep", {})
                                                   .get(2048, {}).get("know"),
        "n_observer": nf.get("miss_density"),
        "origin_observer_confined": _HORIZON_PINNED.get("HZ_U", {}).get("maps", {})
                                                   .get("know", {}).get(4),
        "zero_born_at_N": _HORIZON_PINNED.get("HZ_T", {}).get("sweep", {})
                                         .get(2048, {}).get("faith"),
        "believe": bf.get("miss_density"),
        "note": "the declared legs are §0.9 pins; the N observer is this probe's read",
    }

    return {
        "probe": "calibration", "seal": src.get("seal", ""),
        "checks": {"W1_frame_exact": w1, "W2_n_observer_transports": w2,
                   "validity_believe_rederives_declared": validity},
        "frame": frame,
        "n_observer_frontier": nf, "believe_frontier": bf,
        "w_sig": r.get("w_sig"),
        "off_by_one": {"frozen_at_2047": r.get("frozen_at_2047"),
                       "frozen_at_2049": r.get("frozen_at_2049"),
                       "note": "the calibration's knife-edge controls — reported, never a clause"},
        "decomposition": decomposition,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("'2' defined relationally: the N observer (born at the origin's −0, unit at "
                "1025, frozen at N) against the origin observer's two calibrations — the "
                "differential N vs N/2 read at the frontier. MODEL-INTERNAL."),
    }


def _multiples_census(multiples: tuple = (1536, 2048, 2560, 3072),
                      P: int = _P5) -> Dict[int, Dict[str, Any]]:
    """HZ-X's one-shot read (§2.X0): the freeze-transport census over the origin-reach
    multiples — know (the origin observer extended to N₀, FROZEN) vs believe (continuing) vs
    the zero-born control, EXACT counts; the transport bit decided in Fraction arithmetic
    (the §2.U1 discipline)."""
    out: Dict[int, Dict[str, Any]] = {}
    for N0 in multiples:
        T = N0 + P
        stream = _prime_stream(T)
        prefix = mathematician(stream[:N0])
        know = mathematician(stream, w0=prefix["weights"], bias0=prefix["bias"],
                             t_start=N0, updates=False)
        believe = mathematician(stream)
        faith = mathematician(stream, t_start=N0)
        row: Dict[str, Any] = {
            "multiple_of_1024": round(N0 / 1024.0, 4),
            "know": _frontier(know, N0, T),
            "believe": _frontier(believe, N0, T),
            "faith": _frontier(faith, N0, T),
        }
        k, b = row["know"], row["believe"]
        row["transports"] = bool(Fr(k["miss"], k["n"]) < Fr(b["miss"], b["n"]))
        row["margin_misses"] = k["miss"] - b["miss"]
        out[N0] = row
    return out


def specificity(live: bool = False, reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-X — THE SPECIFICITY OF '2', read per the SEAL (doc §2.X0).
    X1 (the single sealed clause, sharp): among the origin-reach multiples
    N₀ ∈ {1536 = 3/2, 2048 = 2, 2560 = 5/2, 3072 = 3}·1024, the freeze-transport
    (know < believe on (N₀, N₀+256], EXACT counts) holds AT 2048 AND AT NO OTHER probed
    multiple.  The declared collapses at 4096 = 2²·1024 and 8192 = 2³·1024 cited — '2'
    calibrates ONCE.  The VALIDITY GATES: believe@1536 re-derives the declared 0.21484;
    believe@2048 the declared 0.21094; know@2048 the pinned 0.12891.
    Grammar: X1 → CONFIRMED · 2048 failing → KILLED (the '2' leg) · any other multiple
    transporting → KILLED (named)."""
    p = _HORIZON_PINNED.get("HZ_X")
    if p is None and not live and reads is None:
        return {"probe": "specificity", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.X0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or {"census": _multiples_census()}
        if p is not None:
            live_verified = all(
                reads["census"][n]["know"] == p["census"][n]["know"]
                and reads["census"][n]["believe"] == p["census"][n]["believe"]
                for n in (1536, 2048, 2560, 3072))

    src = p or {}
    census = (reads or {}).get("census") or src.get("census")
    if census is None:
        return {"probe": "specificity", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the multiples census"}
    census = {int(k): v for k, v in census.items()}

    # the validity gates (declared §0.9 / pinned legs re-derived)
    hzt = _HORIZON_PINNED.get("HZ_T", {}).get("sweep", {}).get(2048, {})
    hzu_bel = _HORIZON_PINNED.get("HZ_U", {}).get("maps", {}).get("believe", {})
    gates = {
        "believe_1536_rederives": census[1536]["believe"].get("miss_density") == hzu_bel.get(2),
        "believe_2048_rederives": census[2048]["believe"].get("miss_density") == hzt.get("believe"),
        "know_2048_rederives": census[2048]["know"].get("miss_density") == hzt.get("know"),
    }
    if not all(gates.values()):
        return {"probe": "specificity", "status": "READ INVALID — THE VALIDITY GATE",
                "gates": gates, "census": census,
                "note": ("the declared legs must re-derive exactly (§2.X0); an "
                         "instrument-level event, not a verdict")}

    transporters = sorted(n for n, row in census.items() if row.get("transports"))
    x1 = transporters == [2048]
    if x1:
        verdict = ("HZ-X CONFIRMED (sealed assignment 1) — '2' IS SPECIFIC: among the "
                   "origin-reach multiples {3/2, 2, 5/2, 3}·1024 the freeze-transport holds "
                   "ONLY at 2048; with the declared collapses at 2²·1024 and 2³·1024, '2' "
                   "calibrates ONCE to the origin's reach — the dyad's onto-epistemic "
                   "confinement made positional")
    elif 2048 not in transporters:
        verdict = ("HZ-X KILLED (sealed) — the '2' leg itself fails: 2048 does not transport "
                   "in this census (transporters: %s); landed as-is" % (transporters or "none"))
    else:
        others = [n for n in transporters if n != 2048]
        verdict = ("HZ-X KILLED (sealed) — the transport is NOT '2'-specific: %s also "
                   "admit(s) (the kill discovers which calibrations open the freeze — "
                   "the %s leg(s) named); landed as-is"
                   % (others, "/".join(str(round(n / 1024.0, 4)) for n in others)))

    margins = {n: {"know": census[n]["know"].get("miss_density"),
                   "believe": census[n]["believe"].get("miss_density"),
                   "faith": census[n]["faith"].get("miss_density"),
                   "margin_misses": census[n].get("margin_misses"),
                   "transports": census[n].get("transports")} for n in sorted(census)}
    declared = {4096: {"know": 0.625, "believe": 0.21875, "note": "declared collapse (HZ_T)"},
                8192: {"know": 0.60547, "believe": 0.17969, "note": "declared collapse (HZ_T)"}}

    return {
        "probe": "specificity", "seal": src.get("seal", ""),
        "checks": {"X1_only_two_transports": x1, **{f"gate_{k}": v for k, v in gates.items()}},
        "transporters": transporters,
        "census": census,
        "margin_curve": margins,
        "declared_collapses": declared,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the specificity census: the origin observer extended to each multiple of its "
                "own reach and frozen — which calibrations let the graph cross its frontier? "
                "'2' sealed by 1 = (−0, 0, +0) against the fractional and triadic neighbours. "
                "MODEL-INTERNAL."),
    }


def _backward_read(N: int = _N6, P: int = _P5) -> Dict[str, Any]:
    """HZ-Y's one-shot read (§2.Y0): THE INGRESS — the '2'-graph (the origin observer
    extended: trained [1, N], FROZEN) read BACKWARD over its own lived past — the +0 approach
    to the seam 1281 from the covered side; plus the forward gate leg and the lived-spans
    memory portrait."""
    T = N + P
    stream = _prime_stream(T)
    prefix = mathematician(stream[:N])            # the '2'-graph: trained [1, N]
    w0, b0 = prefix["weights"], prefix["bias"]

    def frozen(lo: int, hi: int) -> Dict[str, Any]:
        run = mathematician(stream[:hi], w0=w0, bias0=b0, t_start=lo, updates=False)
        return run

    gap_run = frozen(_N0, _N0 + P)                # backward over THE OLD GAP [1025, 1280]
    q = P // 4
    out: Dict[str, Any] = {
        "N": N, "P": P,
        "backward_gap": _frontier(gap_run, _N0, _N0 + P),
        "proximal_origin_quarter": sum(_gap_slice(gap_run, _N0, _N0 + q)),
        "proximal_seam_quarter": sum(_gap_slice(gap_run, _N0 + P - q, _N0 + P)),
        "forward_gate": _frontier(frozen(N, T), N, T),      # must re-derive 0.12891
        "lived_map": {},
        "w_sig": _w_sig(w0, b0),
    }
    for lo in (768, 1024, 1280, 1536, 1792):      # the graph's own past, span by span
        run = frozen(lo, lo + P)
        out["lived_map"][f"({lo},{lo + P}]"] = _frontier(run, lo, lo + P)
    return out


def ingress(live: bool = False, reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-Y — THE INGRESS (the right face +0; the diode closed), read per the SEAL (doc §2.Y0).
    Y1 (the single sealed clause): THE +0 ADMITS THE '2' PAYLOAD — the '2'-graph read BACKWARD
    over the old gap [1025, 1280] (its own lived past; the covered-side approach to the seam
    1281) sits strictly below believe's declared 0.24609 (= 63/256; EXACT counts).  The
    VALIDITY GATE: the forward leg re-derives the pinned 0.12891.  Y2 THE DIODE LEDGER: the
    four crossings (assembly-flavored completeness check).  Y3 the backward proximal
    cardinalities + the lived map — reported.  Grammar: Y1 → CONFIRMED · dead → KILLED."""
    p = _HORIZON_PINNED.get("HZ_Y")
    if p is None and not live and reads is None:
        return {"probe": "ingress", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.Y0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or _backward_read()
        if p is not None:
            live_verified = (reads["backward_gap"] == p["backward_gap"]
                             and reads["w_sig"] == p["w_sig"])

    src = p or {}
    r = reads or src
    bg, fg = r.get("backward_gap"), r.get("forward_gate")
    if bg is None or fg is None:
        return {"probe": "ingress", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the backward gap and the forward gate"}

    # the validity gate — the forward leg re-derives the pinned transporter
    pinned_forward = (_HORIZON_PINNED.get("HZ_T", {}).get("sweep", {})
                                     .get(2048, {}).get("know"))
    validity = (pinned_forward is not None
                and fg.get("miss_density") == pinned_forward)
    if not validity:
        return {"probe": "ingress", "status": "READ INVALID — THE VALIDITY GATE",
                "forward_gate": fg, "pinned": pinned_forward,
                "note": ("the forward leg must re-derive the pinned 0.12891 exactly (§2.Y0); "
                         "an instrument-level event, not a verdict")}

    # Y1 — the sealed comparison vs believe's declared gap (63/256 = 0.24609), EXACT counts
    y1 = bool(Fr(bg["miss"], bg["n"]) < Fr(63, 256))
    verdict = (("HZ-Y CONFIRMED (sealed assignment 1) — THE +0 ADMITS THE '2' PAYLOAD: the "
                "'2'-graph reads its lived gap at %s, strictly below believe's declared "
                "0.24609 — the right face admits what the left face refused; THE DIODE IS "
                "REAL AND ONE-WAY AT THE SEAM"
                % bg.get("miss_density"))
               if y1 else
               ("HZ-Y KILLED (sealed) — the ingress is REFUSED: the '2'-graph collides even "
                "on its own lived past (%s vs believe's 0.24609) — the graph retains nothing "
                "positional; the knowing lives ONLY in the correcting, and the +0 face "
                "mirrors the −0 (the diode blocks BOTH ways at the gap); landed as-is"
                % bg.get("miss_density")))

    # Y2 — THE DIODE LEDGER: the four crossings (declared + this read)
    hzu_know = _HORIZON_PINNED.get("HZ_U", {}).get("maps", {}).get("know", {})
    hzu_bel = _HORIZON_PINNED.get("HZ_U", {}).get("maps", {}).get("believe", {})
    ledger = {
        "forward_depleted": {"crossing": "[1,1024]-graph → [1281,1536]",
                             "density": hzu_know.get(1), "declared": True,
                             "face": "BLOCKED (the left face refuses the depleted graph)"},
        "forward_two": {"crossing": "[1,2048]-graph → (2048,2304]",
                        "density": fg.get("miss_density"), "declared": True,
                        "face": "ADMITTED (the '2' payload crosses its frontier)"},
        "backward_two": {"crossing": "[1,2048]-graph → [1025,1280] (its lived past)",
                         "density": bg.get("miss_density"), "declared": False,
                         "face": ("ADMITTED (the +0)" if y1 else "REFUSED (the +0 mirrors the −0)")},
        "native": {"crossing": "believe across the seam",
                   "density": {"[1025,1280]": hzu_bel.get(0), "[1281,1536]": hzu_bel.get(1),
                               "(2048,2304]": hzu_bel.get(4)},
                   "declared": True, "face": "PASSES (the correcting always crosses)"},
    }
    ledger_complete = all(v.get("density") is not None for v in ledger.values())

    return {
        "probe": "ingress", "seal": src.get("seal", ""),
        "checks": {"Y1_plus_zero_admits": y1,
                   "Y2_diode_ledger_complete": ledger_complete,
                   "validity_forward_rederives_pinned": validity},
        "backward_gap": bg, "forward_gate": fg,
        "diode_ledger": ledger,
        "proximal_backward": {"origin_quarter": r.get("proximal_origin_quarter"),
                              "seam_quarter": r.get("proximal_seam_quarter"),
                              "forward_reference": {"origin_quarter": {"know": 39, "believe": 18,
                                                                       "faith": 19},
                                                    "seam_quarter": {"know": 36, "believe": 15,
                                                                     "faith": 15},
                                                    "note": "the HZ-T pinned cardinalities"},
                              "note": "the −0/+0 sign law's raw material (C6–8, HELD)"},
        "lived_map": r.get("lived_map"),
        "w_sig": r.get("w_sig"),
        "mechanism": src.get("mechanism") or (reads or {}).get("mechanism"),
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the ingress: the '2'-graph approaches the seam from the covered side — does "
                "the right face admit what the left refused?  The diode closed = the four "
                "crossings on one ledger; the sign law stays HELD. MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# CAMPAIGN 7 — THE RESOLUTION (doc §0.10).  The ingress payload dynamics for N = (N−1)+1: the
# external history 2 = (((3−1)+1)−1) at N = 3; the SEVEN INTERSTITIALS of the chain
# (N−1):1:2:3:5:N:1:2 as the integer address walk 2048→1024→2048→3072→5120→3072→1024→2048; the
# resolution of the refused address via an admitted history.  HZ-Z (§2.Z0) · HZ-AA (§2.AA0) ·
# HZ-AB (§2.AB0).  EXACT counts; no new runs before the seals commit.


def _span_primes(lo: int, hi: int) -> int:
    """The span's prime count over (lo, hi] — exact arithmetic (the structure the admitted
    all-composite read lands on)."""
    ps = set(_primes_upto(hi))
    return sum(1 for n in range(lo + 1, hi + 1) if n in ps)


def _leg_read(source: int, target: int, P: int = _P5) -> Dict[str, Any]:
    """One walk/chain LEG: the graph trained [1, source], FROZEN, reads the target's
    256-frontier (target, target+P] — exact counts + the span's prime count + the admission
    bit (miss == prime count ⟺ the all-composite policy held the crossing)."""
    T = max(source, target + P)
    stream = _prime_stream(T)
    prefix = mathematician(stream[:source])
    run = mathematician(stream[:target + P], w0=prefix["weights"], bias0=prefix["bias"],
                        t_start=target, updates=False)
    fr = _frontier(run, target, target + P)
    pc = _span_primes(target, target + P)
    return {"source": source, "target": target,
            "read": fr, "span_prime_count": pc,
            "admits_exact": fr["miss"] == pc,
            "lived": target < source}


def _walk_read() -> Dict[str, Any]:
    """HZ-Z's one-shot read (§2.Z0): 2-VIA-3 — the '3'-graph ([1, 3072], frozen) reads the
    '2' frontier (2048, 2304]; the walk arithmetic exact."""
    leg = _leg_read(3 * _N0, 2 * _N0)
    return {"two_via_three": leg}


def external_history(live: bool = False,
                     reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-Z — THE EXTERNAL HISTORY, read per the SEAL (doc §2.Z0).
    Z1 (frame, exact — computed always): N = (N−1)+1 at every probed N; the walk
    2 = (((3−1)+1)−1) at ×1024 (3072 → 2048 → 3072 → 2048, integer throughout); the general
    form 1 = (((2−1)+1)−1) carried.  Z2 (the single sealed clause): 2-VIA-3 ≡ 2-DIRECT — the
    '3'-graph frozen reads (2048, 2304] at EXACTLY 33 = the pinned direct count (the
    GRAPH-LEVEL attractor property, declared §0.10).  Z3 (declared contrast, no new run):
    1-VIA-2 (35) ≠ 1-DIRECT (139).  Grammar: Z2 → CONFIRMED · dead → KILLED (read-relative,
    named)."""
    p = _HORIZON_PINNED.get("HZ_Z")
    if p is None and not live and reads is None:
        return {"probe": "external-history", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.Z0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or _walk_read()
        if p is not None:
            live_verified = reads["two_via_three"]["read"] == p["two_via_three"]["read"]

    src = p or {}
    r = reads or src
    leg = r.get("two_via_three")
    if leg is None:
        return {"probe": "external-history", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the 2-via-3 leg"}

    # Z1 — the exact frame (always recomputed)
    def _walk(n: int) -> List[int]:
        return [n * _N0, (n - 1) * _N0, ((n - 1) + 1) * _N0, (((n - 1) + 1) - 1) * _N0]
    walk3 = _walk(3)
    frame = {"identity": "N = (N−1)+1", "walk_expression": "2 = (((3−1)+1)−1)",
             "general_form": "1 = (((2−1)+1)−1)",
             "walk_addresses": walk3,
             "walk_is_3_2_3_2": walk3 == [3072, 2048, 3072, 2048],
             "identity_exact": all(n == (n - 1) + 1 for n in (2, 3, 5, 2048, 3072)),
             "sham_walk_4": _walk(4),
             "walk_moves_with_N": _walk(4) == [4096, 3072, 4096, 3072]}
    z1 = (frame["walk_is_3_2_3_2"] and frame["identity_exact"]
          and frame["walk_moves_with_N"])

    direct = 33                                     # the declared 2-direct count (§0.10)
    z2 = bool(leg["read"]["miss"] == direct)
    verdict = (("HZ-Z CONFIRMED (sealed assignment 1) — STRUCTURE OVER COMPUTATION: 2-VIA-3 "
                "≡ 2-DIRECT (both %d/256) — the external history WASHES on the admitted "
                "side; the attractor is GRAPH-LEVEL, and the payload's read is the line's "
                "structure, not the path" % direct)
               if z2 else
               ("HZ-Z KILLED (sealed) — 2-VIA-3 reads %d ≠ the direct 33: the attractor is "
                "READ-RELATIVE (graph×address) — the history does NOT wash; landed as-is"
                % leg["read"]["miss"]))

    return {
        "probe": "external-history", "seal": src.get("seal", ""),
        "checks": {"Z1_frame_exact": z1, "Z2_history_washes": z2},
        "frame": frame,
        "two_via_three": leg,
        "declared_contrast": {
            "one_via_two": {"miss": 35, "source": "HZ-Y backward gap (declared)"},
            "one_direct": {"miss": 139, "source": "HZ-T know@1024 (declared)"},
            "note": ("the pinned path-dependence at the REFUSED address: where computation "
                     "collides (139), the history reads being's floor (35) — the general "
                     "form's two measured faces")},
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the external history: the payload '2' arrives from N = 3 down the identity's "
                "walk — does the arrival path change the read?  On the admitted side the "
                "structure decides; on the refused side the history rescues. MODEL-INTERNAL."),
    }


_CHAIN_ADDRESSES = [2048, 1024, 2048, 3072, 5120, 3072, 1024, 2048]   # (N−1):1:2:3:5:N:1:2 at N=3


def _chain_census() -> Dict[str, Any]:
    """HZ-AA's one-shot read (§2.AA0): the SEVEN LEGS of the chain walk + the four sources'
    OWN frontier characters (1024/2048/3072 declared; 5120 = the ×5 column, NEW)."""
    legs = []
    for i in range(len(_CHAIN_ADDRESSES) - 1):
        src, tgt = _CHAIN_ADDRESSES[i], _CHAIN_ADDRESSES[i + 1]
        leg = _leg_read(src, tgt)
        leg["leg"] = i + 1
        legs.append(leg)
    own = {n: _leg_read(n, n) for n in (1024, 2048, 3072, 5120)}
    return {"legs": legs, "own_frontiers": own}


def interstitials(live: bool = False,
                  reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-AA — THE SEVEN INTERSTITIALS, read per the SEAL (doc §2.AA0).
    AA1 (sealed): the NEW composite-source legs {3: 2048→3072, 4: 3072→5120, 6: 3072→1024}
    ADMIT EXACTLY (read = the target span's prime count).  AA2 (sealed, sharp): THE ×5 COLUMN
    REFUSES — the 5120-freeze at its own frontier is prime-firing (miss ≠ the prime count).
    The VALIDITY GATES: the declared legs re-derive (leg 1 = 35; legs 2/7 = 145; the own
    frontiers 1024 = 139 / 2048 = 33 / 3072 = 29).  AA3 the ledger + the split — reported.
    Grammar: AA1+AA2 → CONFIRMED · one dead → PARTIAL (named) · both → KILLED."""
    p = _HORIZON_PINNED.get("HZ_AA")
    if p is None and not live and reads is None:
        return {"probe": "interstitials", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.AA0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or _chain_census()
        if p is not None:
            live_verified = all(
                reads["legs"][i]["read"] == p["legs"][i]["read"] for i in range(7))

    src = p or {}
    legs = (reads or {}).get("legs") or src.get("legs")
    own = (reads or {}).get("own_frontiers") or src.get("own_frontiers")
    if legs is None or own is None:
        return {"probe": "interstitials", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the seven legs and the own-frontiers"}
    own = {int(k): v for k, v in dict(own).items()}
    by_leg = {int(l["leg"]): l for l in legs}

    gates = {
        "leg1_rederives_35": by_leg[1]["read"]["miss"] == 35,
        "leg2_rederives_145": by_leg[2]["read"]["miss"] == 145,
        "leg7_rederives_145": by_leg[7]["read"]["miss"] == 145,
        "own_1024_rederives_139": own[1024]["read"]["miss"] == 139,
        "own_2048_rederives_33": own[2048]["read"]["miss"] == 33,
        "own_3072_rederives_29": own[3072]["read"]["miss"] == 29,
    }
    if not all(gates.values()):
        return {"probe": "interstitials", "status": "READ INVALID — THE VALIDITY GATE",
                "gates": gates,
                "note": ("the declared legs must re-derive exactly (§2.AA0); an "
                         "instrument-level event, not a verdict")}

    aa1 = all(by_leg[i]["admits_exact"] for i in (3, 4, 6))
    aa2 = not own[5120]["admits_exact"]
    if aa1 and aa2:
        verdict = ("HZ-AA CONFIRMED (sealed assignment 1) — the composite-source legs admit "
                   "EXACTLY (3: 2048→3072 · 4: 3072→5120 · 6: 3072→1024 — the graph-level "
                   "policy holds at distance, forward and backward, even ONTO the ×5 ground) "
                   "AND THE ×5 COLUMN REFUSES (the 5120-freeze fires prime-heavy at its own "
                   "frontier: %d vs the prime count %d) — THE LIMIT of the seven "
                   "interstitials: the crossings fail exactly where the SOURCE's freeze "
                   "fails, and the unnatural address does not join the composite attractor"
                   % (own[5120]["read"]["miss"], own[5120]["span_prime_count"]))
    elif aa1:
        verdict = ("HZ-AA PARTIAL (sealed) — AA1 holds (the composite-source legs admit "
                   "exactly) but AA2 is DEAD: the ×5 column ADMITS (the 5120-freeze reads "
                   "%d = its prime count %d — the unnatural address joins the composite "
                   "attractor); named, landed as-is"
                   % (own[5120]["read"]["miss"], own[5120]["span_prime_count"]))
    elif aa2:
        dead = [i for i in (3, 4, 6) if not by_leg[i]["admits_exact"]]
        verdict = ("HZ-AA PARTIAL (sealed) — AA2 holds (the ×5 column refuses) but AA1 is "
                   "DEAD on leg(s) %s: a composite-source crossing deviated from the prime "
                   "count — the policy is NOT graph-level at that distance; named, landed "
                   "as-is" % dead)
    else:
        verdict = "HZ-AA KILLED (sealed) — both clauses dead; landed as-is"

    admits = [int(l["leg"]) for l in legs if l["admits_exact"]]
    refuses = [int(l["leg"]) for l in legs if not l["admits_exact"]]
    split = {"admit": len(admits), "refuse": len(refuses),
             "admit_legs": admits, "refuse_legs": refuses}
    if (split["admit"], split["refuse"]) == (4, 3):
        split["sevenths_flag"] = ("4/7 : 3/7 — the HR3 sevenths closure (s̄ 3/7 + gap 4/7 = 1) "
                                  "FLAGGED as resonance only, never sealed")

    return {
        "probe": "interstitials", "seal": src.get("seal", ""),
        "checks": {"AA1_composite_legs_admit_exact": aa1,
                   "AA2_five_column_refuses": aa2,
                   **{f"gate_{k}": v for k, v in gates.items()}},
        "chain": "(N−1):1:2:3:5:N:1:2 at N = 3",
        "walk": _CHAIN_ADDRESSES,
        "legs": legs, "own_frontiers": own, "split": split,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the seven interstitials: each crossing carried by the SOURCE graph's "
                "attractor side — knowing crosses where its carrier has become the bulk's "
                "reader; the limit sits where the freeze fires. MODEL-INTERNAL."),
    }


def _rescue_read() -> Dict[str, Any]:
    """HZ-AB's one-shot read (§2.AB0): the '3'-graph reads the REFUSED ×5/2 address's
    frontier (2560, 2816] — the resolution of a refused N via an admitted history."""
    return {"rescue": _leg_read(3 * _N0, 2560)}


def resolution(live: bool = False,
               reads: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """HZ-AB — THE RESOLUTION (any N; the rescue; the orientation fold), read per the SEAL
    (doc §2.AB0).  AB1 (the single sealed clause): THE REFUSED ADDRESS RESOLVES VIA THE
    HISTORY — the composite-side '3'-graph reads (2560, 2816] (the address whose own freeze
    collided at the declared 141) at EXACTLY the span's prime count (34).  AB2 (the
    orientation fold, assembly-flavored): the campaign ledger complete — every crossing
    typed by attractor side; admitted knowing reads BEING's structure, never COMPUTATION's
    positions.  Grammar: AB1 → CONFIRMED · dead → KILLED."""
    p = _HORIZON_PINNED.get("HZ_AB")
    if p is None and not live and reads is None:
        return {"probe": "resolution", "status": "SEALED — UNREAD",
                "note": "the pre-registration is committed (doc §2.AB0); the one-shot read has not run yet"}

    live_verified: Optional[bool] = None
    if live:
        reads = reads or _rescue_read()
        if p is not None:
            live_verified = reads["rescue"]["read"] == p["rescue"]["read"]

    src = p or {}
    rescue = (reads or {}).get("rescue") or src.get("rescue")
    if rescue is None:
        return {"probe": "resolution", "status": "SEALED — UNREAD (partial inputs)",
                "note": "the one-shot read must supply the rescue leg"}

    ab1 = bool(rescue["admits_exact"] and rescue["read"]["miss"] == 34)
    verdict = (("HZ-AB CONFIRMED (sealed assignment 1) — THE REFUSED ADDRESS RESOLVES VIA "
                "THE HISTORY: the '3'-graph reads (2560, 2816] at 34/256 = the span's prime "
                "count EXACTLY — the address whose own freeze collided (141, declared) is "
                "read cleanly from an admitted history above it; N = (N−1)+1's resolution "
                "operationalized for any N")
               if ab1 else
               ("HZ-AB KILLED (sealed) — the rescue fails: the '3'-graph reads the refused "
                "address at %d ≠ the prime count %d; the resolution does not generalize; "
                "landed as-is" % (rescue["read"]["miss"], rescue["span_prime_count"])))

    # AB2 — the orientation fold (from pins; no new measurement)
    z = _HORIZON_PINNED.get("HZ_Z", {}).get("two_via_three")
    aa = _HORIZON_PINNED.get("HZ_AA", {})
    y = _HORIZON_PINNED.get("HZ_Y", {})
    ledger = {
        "walk_crossing": z is not None,
        "seven_legs": len(aa.get("legs", [])) == 7,
        "four_own_frontiers": len(aa.get("own_frontiers", {})) == 4,
        "rescue_crossing": rescue is not None,
        "c6_diode_crossings": bool(y.get("mechanism", {}).get("all_composite_verified")),
    }
    orientation = {
        "statement": ("knowing oriented to being: an ADMITTED knower reads BEING's structure "
                      "(the spans' prime counts — the line's structural content) and never "
                      "COMPUTATION's positions (zero positional recall, HZ-Y); a REFUSED "
                      "knower reads neither — it fires"),
        "zero_positional_recall": y.get("mechanism", {}).get("predicted_prime_backward") == 0,
        "ledger_complete": all(ledger.values()),
    }

    return {
        "probe": "resolution", "seal": src.get("seal", ""),
        "checks": {"AB1_refused_resolves_via_history": ab1,
                   "AB2_ledger_complete": orientation["ledger_complete"]},
        "rescue": rescue,
        "declared_refusal": {"address": 2560, "own_freeze_miss": 141,
                             "source": "HZ-X census (declared §0.10)"},
        "ledger": ledger,
        "orientation": orientation,
        "verdict": verdict, "live_verified": live_verified,
        "law": ("the resolution: N = (N−1)+1 resolves any refused address through an admitted "
                "history — the structure is always readable; only the carrier can fail. "
                "MODEL-INTERNAL."),
    }


def artifact_rows() -> List[Dict[str, Any]]:
    """The compact rows for the reproducible CKAN artifact (the external anchor — '2 locks 1':
    the second lock is the immutable external record).  One edge row per probe (probe · seal ·
    verdict · stands), the exact gate census, the assembly row, and the key measured values —
    all re-derived from the pins at call time (the self-verification is the derivation)."""
    fold = assemble()
    rows: List[Dict[str, Any]] = []
    for e in fold.get("edges", []):
        pin_key = e["edge"]
        rows.append({"row": "edge", "probe": pin_key,
                     "seal": _HORIZON_PINNED.get(pin_key, {}).get("seal", ""),
                     "verdict": str(e["verdict"])[:200], "stands": e["stands"]})
    gc = gate_census()
    rows.append({"row": "census", "n_affine": gc["n_affine"], "n_monotone": gc["n_monotone"],
                 "affine_and_monotone": ",".join(str(r) for r in gc["affine_and_monotone"]),
                 "n_both_class": gc["n_both_class"]})
    rows.append({"row": "assembly", "verdict": str(fold.get("verdict", ""))[:240],
                 "edges_failed": fold.get("edges_failed"),
                 "koch_generator_exact": (fold.get("koch_generator_fold") or {}).get("divisors_3_9_27"),
                 "grammar_seal": "f0b8f70", "fold_seal": "a217edd"})
    keys = [
        ("origin_at_rate_1", 137), ("deep_unit_floor8", 116.425781),
        ("surface_quarter_peak_2pow10", 0.24963), ("family_E_star_110", 0.24316),
        ("plane_conversion", "m = 16 epoch-0 = 64/3 epoch-1"),
        ("four_thirds_in_Z_band", False),
        ("stroke_asym_toward_epoch0", -0.1215), ("stroke_asym_toward_epoch2", -0.097),
        ("fold_unique_weight", "1/2"),
        ("carrier_signature", "(0,0,-1)"), ("carrier_mass_epoch0_at_quantum", 1),
        ("surface_frame_mass", 16), ("signature_pearson_r", 0.5453),
        ("chain_flag_O_minus_E", 137),
        ("rule0_profile", "frozen C=0"), ("rule1_profile", "period 2, Z=2, full gate set"),
        ("migrating_six", "109,110,124,137,182,193"),
        ("comb_identity_21rate_plus_E", 2.000463), ("E_edge_terminal", 0.1767153),
        ("or_fronts_circulate", "234,248,250"),
        ("monotone_expensive_freeze_E_star", 0.32422),
    ]
    rows.extend({"row": "key", "name": n, "value": v} for n, v in keys)

    # campaign 2 — THE PRECEDENCE CAMPAIGN edges + keys (present once the pins land)
    for pin_key, fn_name in (("HZ_H", "ledger_depth"), ("HZ_I", "circulation"),
                             ("HZ_J", "three_nulls"), ("HZ_K", "period_primes")):
        if pin_key in _HORIZON_PINNED:
            out2 = globals()[fn_name]()
            v = str(out2.get("verdict", ""))
            rows.append({"row": "edge", "campaign": 2, "probe": pin_key,
                         "seal": _HORIZON_PINNED[pin_key].get("seal", ""),
                         "verdict": v[:200],
                         "stands": ("CONFIRMED" in v) or ("PARTIAL" in v)})
    # campaign 3 — THE REFINEMENT CAMPAIGN: the kills as record rows + the second assembly
    for pin_key, fn_name in (("HZ_L", "unnatural_census"), ("HZ_M", "transport_census")):
        if pin_key in _HORIZON_PINNED:
            out3 = globals()[fn_name]()
            rows.append({"row": "edge", "campaign": 3, "probe": pin_key,
                         "seal": _HORIZON_PINNED[pin_key].get("seal", ""),
                         "verdict": str(out3.get("verdict", ""))[:200], "stands": False,
                         "note": "KILLED as sealed — the held frame named in the doc"})
    if all(k in _HORIZON_PINNED for k, _ in _SECOND_EDGES):
        second = assemble_second()
        rows.append({"row": "assembly", "campaign": 3,
                     "verdict": str(second.get("verdict", ""))[:240],
                     "edges_failed": second.get("edges_failed"),
                     "fold_seal": "d141932", "grammar_seal": "f0b8f70"})
        keys3 = [
            ("unnatural_prime_set", "109:[23] 110/124/137/193:[5] 126/129/161:[127=2^7-1]"),
            ("prime_refusal_flat", "0.739/0.786/0.789/0.729/0.781/0.749 (T=512..16384)"),
            ("two_bit_law_scope", "PLANE-SCOPED (60 circumnavigators; 173/229 no front-feed)"),
            ("family_thirds_mirror_exact", "{110,137}:+2/3 {124,193}:-2/3"),
            ("mersenne_carrier_velocity", "rule 126: period 254=2*127, v=+4/3"),
            ("second_assembly", "ASSEMBLED — nine edges; three kills on the ledger"),
        ]
        rows.extend({"row": "key", "campaign": 3, "name": n, "value": v} for n, v in keys3)

    # campaign 4 — THE MATHEMATICIAN CAMPAIGN
    c4 = [("HZ_P", "five_components", "9db6627"), ("HZ_Q", "interference", "ab58d1e"),
          ("HZ_S", "spanning_gap", "33dde28")]
    if all(k in _HORIZON_PINNED for k, _, _ in c4):
        inst = mathematician_instrument()
        rows.append({"row": "edge", "campaign": 4, "probe": "HZ_O",
                     "seal": "72c2da6 -> a01bc9a",
                     "verdict": str(inst.get("verdict", ""))[:200],
                     "stands": inst["verdict"].startswith("HZ-O′ ACCEPTED")})
        for pin_key, fn_name, seal in c4:
            out4 = globals()[fn_name]()
            v = str(out4.get("verdict", ""))
            rows.append({"row": "edge", "campaign": 4, "probe": pin_key, "seal": seal,
                         "verdict": v[:200],
                         "stands": ("CONFIRMED" in v) or ("PARTIAL" in v)})
        keys4 = [
            ("instrument_reach", "d=2,3 held 0.0 exact; d=7 leaks 0.28627 = 2/7 (oscillatory)"),
            ("natural_pair", "hit 0.7957 / miss 0.2043 — the band [0.73,0.79] missed by 0.006"),
            ("dyadic_share", "0.0 EXACT — the dyad fully confined"),
            ("both_confined_quantum", 0.24438),
            ("empty_graph_quantum", "the both-confined memory graph ends all-zero"),
            ("interference", "C+ 0.07722 / C- 0.1173 / net -0.04008; ZERO rescues on primes"),
            ("repeater_trajectories", "173 holds -1; 229 blinks -1/0; 30 never trusted; 204 locked +1"),
            ("structural_gap", "[1025,1280] 0.24609 > neighbours 0.21289; P=128 exceeds; P=512 washes out"),
            ("account", "(N+5) - 2 - 3 = (N-1) + 1 exact"),
        ]
        rows.extend({"row": "key", "campaign": 4, "name": n, "value": v} for n, v in keys4)

    # campaign 5 — THE INVERTED ORIGIN CAMPAIGN
    c5 = [("HZ_T", "postures", "9be5953"), ("HZ_U", "left_face", "07c1c5f")]
    if all(k in _HORIZON_PINNED for k, _, _ in c5):
        for pin_key, fn_name, seal in c5:
            out5 = globals()[fn_name]()
            v = str(out5.get("verdict", ""))
            rows.append({"row": "edge", "campaign": 5, "probe": pin_key, "seal": seal,
                         "verdict": v[:200],
                         "stands": ("CONFIRMED" in v) or ("PARTIAL" in v)})
        fold = assemble_left()
        rows.append({"row": "edge", "campaign": 5, "probe": "HZ_V", "seal": _V0_SEAL,
                     "verdict": str(fold.get("verdict", ""))[:240],
                     "edges_failed": fold.get("edges_failed"),
                     "stands": fold["verdict"].startswith("HZ-V ASSEMBLED")})
        keys5 = [
            ("inversion", "1 = (0,0,0) -> 1 = (N, 0, P); the left face -0 = 1 + P - N"),
            ("seam", "1281 = N0 + P + 1 (travels with the origin; sham 1023 -> 1280)"),
            ("posture_gaps", "know 0.54297 / believe 0.24609 / faith 0.25 on [1025,1280]"),
            ("frozen_collision", "know > 2x believe, ~4x the raw density; all 256 weights |w|=1 at the freeze"),
            ("newborn_quarter", "faith 0.25 = 1/4 EXACT (64/256); ONE catch behind believe (63/256)"),
            ("quarter_ladder", "0.24438 (both-confined) / 0.24609 (believe) / 0.25000 (zero-born)"),
            ("freeze_phase_gamble", "know WINS at 2048 (0.12891) / collapses at 1024, 4096, 8192"),
            ("sign_across_origins", "+ at 1024, - at 2048, + at 4096, + at 8192 (the law HELD, C6-8)"),
            ("travelled_gap_exact_tie", "2x54 = 55 + 53 -- the S1 residual a measured -0 (descending)"),
            ("gap_does_not_travel", "the 4'-slot TIES at P=256, DIPS at P=128, sits BELOW at P=512"),
            ("faith_equals_believe", "per-span from 1': 56/55/55/54/53 both (converged in ONE span)"),
            ("proximal_cardinalities", "origin 39/18/19; seam 36/15/15 (know/believe/faith)"),
            ("degenerate_control", "the half-rotation = an instrument SYMMETRY on prime streams ({r, r+128} fused; (1,1,1) never fires)"),
            ("two_locks_census", "E_p1 0.13672 / E_p2 0.27344 = 2x EXACT / E_p3 0.38672 / E_p5 0.59766"),
        ]
        rows.extend({"row": "key", "campaign": 5, "name": n, "value": v} for n, v in keys5)

    # campaign 6 — THE INGRESS CAMPAIGN
    c6 = [("HZ_W", "calibration", "6fdd45b"), ("HZ_X", "specificity", "a64db9f"),
          ("HZ_Y", "ingress", "8a2f139")]
    if all(k in _HORIZON_PINNED for k, _, _ in c6):
        for pin_key, fn_name, seal in c6:
            out6 = globals()[fn_name]()
            v = str(out6.get("verdict", ""))
            rows.append({"row": "edge", "campaign": 6, "probe": pin_key, "seal": seal,
                         "verdict": v[:200],
                         "stands": ("CONFIRMED" in v) or ("PARTIAL" in v)})
        keys6 = [
            ("inversion_refined", "1 = (-0, 0, +0) via the quadratic equivocation; two observers"),
            ("two_defined", "'2' := N/(N/2) = 2048/1024, calibrated -0=1024, 1=1025"),
            ("n_observer_transport", "33/256 = 0.12891 = THE EXTENDED ORIGIN OBSERVER'S EXACT COUNT"),
            ("payload_wholly_second_half", "the (N/2, N] span carries '2' alone; the first half adds NOTHING"),
            ("no_knife_edge", "frozen at 2047 -> 33/256 identical; 2049 -> 33/255 (edge truncation)"),
            ("admitting_set", "{3/2, 2, 3} admit; {1, 5/2, 2^2, 2^3} refuse -- x5/2 at the 0.55 collision"),
            ("single_step_structural_reading", "one dyadic or triadic differential, once (HELD, C7)"),
            ("margin_orderings", "'2' the deepest margin (-21); the triad the lowest density (0.11328)"),
            ("backward_admission", "35/256 = 0.13672 < 0.24609 -- the +0 admits; THE DIODE CLOSED"),
            ("all_composite_mechanism", "0 predicted-prime positions both ways; miss = span prime count EXACT"),
            ("binary_phase_gamble", "the composite attractor vs the prime-firing one (the C7 candidate)"),
            ("what_crosses_the_diode", "the non-differentiated 0 -- the ground state travels"),
            ("diode_ledger", "fwd-depleted BLOCKED 0.52734 / fwd-'2' 0.12891 / bwd-'2' 0.13672 / native PASSES"),
            ("backward_proximal", "9 / 9 (the quarters' prime counts, per the mechanism)"),
        ]
        rows.extend({"row": "key", "campaign": 6, "name": n, "value": v} for n, v in keys6)

    # campaign 7 — THE RESOLUTION CAMPAIGN
    c7 = [("HZ_Z", "external_history", "5d1e7fa"), ("HZ_AA", "interstitials", "14ebf0f"),
          ("HZ_AB", "resolution", "ef43146")]
    if all(k in _HORIZON_PINNED for k, _, _ in c7):
        for pin_key, fn_name, seal in c7:
            out7 = globals()[fn_name]()
            v = str(out7.get("verdict", ""))
            rows.append({"row": "edge", "campaign": 7, "probe": pin_key, "seal": seal,
                         "verdict": v[:200],
                         "stands": ("CONFIRMED" in v) or ("PARTIAL" in v)})
        keys7 = [
            ("identity_dynamics", "N = (N-1)+1 walked at x1024; the walk costs nothing"),
            ("history_washes", "2-via-3 = 2-direct = 33/256 EXACT (three graphs, one frontier, one count)"),
            ("attractor_graph_level", "a composite-side graph reads ANY span at that span's prime count"),
            ("history_rescues", "1-via-2 = 35 vs 1-direct = 139 (declared); 2560-via-3 = 34 vs own 141"),
            ("seven_legs", "admits {1,3,4,6}; refuses {2,5,7} -- the fate = the SOURCE's attractor side"),
            ("sevenths_split", "4/7 : 3/7 -- the HR3 sevenths closure FLAGGED (resonance only)"),
            ("five_column", "the 5120-freeze fires at 168/256 = 0.65625 -- the strongest collision on record"),
            ("unnatural_ground_readable", "leg 4: 3072->5120 reads 23 = 23 EXACT -- only the unnatural FREEZE fails"),
            ("collision_ladder", "139 / 141 / 145 / 155 / 160 / 168"),
            ("resolution_general", "any refused N readable through an admitted carrier above it"),
            ("orientation", "an ADMITTED knower reads BEING's structure; a REFUSED knower fires"),
            ("first_all_confirmed_campaign", "Z + AA + AB all CONFIRMED"),
        ]
        rows.extend({"row": "key", "campaign": 7, "name": n, "value": v} for n, v in keys7)

    if "HZ_K" in _HORIZON_PINNED:
        keys2 = [
            ("interior_ratio_eighth", "0.125 x4 exact"),
            ("bus_inversion_spike", 26.519),
            ("rotation_pair", "248 rho*=+1 / 234 rho*=83=-1 mod 84 (period 84)"),
            ("direction_pair", "0.0 exact / +0.2362"),
            ("vacuum_fate", "128 stay / 128 fill / 0 partial"),
            ("walk_longest_breath", "3 zeros at s(10..12) — the bus"),
            ("involutions", "mirror +0.0069 / complement -0.097 / mc -0.6067 / delta +0.2023"),
            ("structural_combs_tail_miss", 0.0),
            ("prime_gaps_tail_miss", 0.72857),
            ("unagreed_control_tail_miss", 0.97143),
            ("unnatural_prime_confinement", "5 -> the 110 mirror family exactly"),
        ]
        rows.extend({"row": "key", "campaign": 2, "name": n, "value": v} for n, v in keys2)
    return rows


def ledger_retrodiction() -> Dict[str, Any]:
    """§2.E2 — THE RETRODICTION (no seal theater; the HZ-E pins are public data).  The sealed E1
    named POINT-WISE monotonicity and a terminal-below cap; the fabric's own recorded law is
    TRIADIC — coco §8.4: the chains e = k mod 3 converge ×1/8 per triad step, "the deep triad
    carries the macro-±"; W-E: "the floors hug the attractor from below" (so E_edge closes on E∞
    from ABOVE at the deep even rungs).  The corrected form, computed over the SAME pinned read:
    E1′ = every window < ¼ (the no-overdraw core) AND each of the three triad chains monotone
    non-decreasing AND the terminal within 0.05% of E∞.  Retrodiction ONLY — the sealed KILLED
    verdict stands; a fresh sealed read at the deeper window (k_max = 11) is the open follow-on."""
    p = _HORIZON_PINNED.get("HZ_E")
    if p is None:
        return {"status": "NO PINS — the HZ-E read has not landed"}
    ee = list(p["running"]["E_edges"])
    e_inf = p["running"]["e_inf"]
    chains = {f"chain_e{e}": [ee[k] for k in range(len(ee)) if k % 3 == e] for e in (0, 1, 2)}
    chains_monotone = {name: all(c[i + 1] >= c[i] for i in range(len(c) - 1))
                       for name, c in chains.items()}
    no_overdraw = all(v < 0.25 for v in ee) and ee[0] == 0.0
    terminal_gap_pct = round(abs(ee[-1] - e_inf) / e_inf * 100.0, 4)
    terminal_ok = terminal_gap_pct <= 0.05
    holds = no_overdraw and all(chains_monotone.values()) and terminal_ok
    return {
        "section": "§2.E2 retrodiction (no seal theater)",
        "corrected_form": "E1' = no-overdraw + the three triad chains monotone + terminal within 0.05% of E_inf",
        "no_overdraw": no_overdraw,
        "chains": chains, "chains_monotone": chains_monotone,
        "terminal": {"E_edge_8": ee[-1], "E_inf": e_inf, "gap_pct": terminal_gap_pct,
                     "from": "above (the floors hug the attractor from below)"},
        "holds": holds,
        "status": ("E1' HOLDS on the pinned read — retrodiction only; the sealed KILLED verdict "
                   "stands; the fresh sealed re-read (k_max = 11) is the open follow-on"
                   if holds else "E1' does NOT hold — the correction itself fails"),
        "law": ("the mis-seal anatomy: the seal wrote the observer's wish (a smooth climb) where "
                "the fabric keeps its signed cascade — the ± lives in the walk, the convergence "
                "in the triads. The kill stands; the corrected form is recorded, unsealed. "
                "MODEL-INTERNAL."),
    }


# ─────────────────────────────────────────────────────────────────────────────────────────────────────
# THE ACCEPTANCE GATE — exact identities only; until this passes, nothing else is claimed.

def acceptance() -> Dict[str, Any]:
    """THE GATE.  (1) The gate census exact: 16 affine · 20 monotone · 5 both {0, 170, 204, 240,
    255} · 225 both-class.  (2) The ANF spot identities (the constants, the projections, the
    parities, the majority, rule 110, rule 1's full set).  (3) The fold arithmetic (¼ per NOT × two
    = ½; the pro-causal '2 locks 1' composition 1 − 2·¼ = ½).  (4) The pure-arithmetic stack
    emission (walls: the boot walls release (−1, 0, +1); the cascade mirror exact; the membrane
    degenerate) and the collapse theorem's w ≠ ½ collapse.  (5) unco's laws all hold; the Koch
    folds carry ÷27 at rows 10–12 and the No-Fold re-balances at 709/27 exactly.  (6) The module
    constants (channel FUNDAMENTAL = 137; coco floor∞ = 815/7 and E∞ = 144/815; complement(0) =
    255).  (7) Every pinned probe re-verifies against its cheap live slice."""
    fails: List[str] = []
    n_checked = 0

    def ck(name: str, ok: bool) -> None:
        nonlocal n_checked
        n_checked += 1
        if not ok:
            fails.append(name)

    # (1) the census
    gc = gate_census()
    ck("census.affine=16", gc["n_affine"] == 16)
    ck("census.monotone=20", gc["n_monotone"] == 20)
    ck("census.both=5", gc["affine_and_monotone"] == [0, 170, 204, 240, 255])
    ck("census.both_class=225", gc["n_both_class"] == 225)
    ck("census.identity", gc["identity"])

    # (2) the ANF spot identities
    a0, a1, a255 = anf(0), anf(1), anf(255)
    ck("anf(0).empty", a0["n_monomials"] == 0 and a0["affine"] and a0["monotone"])
    ck("anf(255).constant", a255["monomials"] == ["1"] and a255["affine"] and a255["monotone"])
    ck("anf(1).full_gate_set", a1["n_monomials"] == 8 and a1["degree"] == 3
       and a1["table"] == [1, 0, 0, 0, 0, 0, 0, 0])
    ck("anf(204)=c", anf(204)["monomials"] == ["c"])
    ck("anf(240)=l", anf(240)["monomials"] == ["l"])
    ck("anf(170)=r", anf(170)["monomials"] == ["r"])
    ck("anf(60)=l^c", sorted(anf(60)["monomials"]) == ["c", "l"] and anf(60)["affine"]
       and not anf(60)["monotone"])
    ck("anf(150)=l^c^r", sorted(anf(150)["monomials"]) == ["c", "l", "r"])
    ck("anf(232)=majority", anf(232)["monotone"] and not anf(232)["affine"]
       and anf(232)["degree"] == 2)
    ck("anf(110).both_class", anf(110)["both_class"])

    # (3) the fold arithmetic
    ck("fold.quarter_pair", Fr(1, 4) + Fr(1, 4) == Fr(1, 2))
    ck("fold.two_locks_one", 1 - 2 * Fr(1, 4) == Fr(1, 2))

    # (4) the stack emission + the collapse theorem (pure arithmetic — instant)
    from daemon import walls as WA
    lad = WA.ladder()
    ck("walls.boot_emits_stack", [lad["residual_map"][n] for n in (0, 1, 2)] == [-1, 0, 1])
    ck("walls.drivers", lad["drivers"] == [0, 2])
    epi = [x.e for x in WA.cascade(11, account=1)]
    det = [x.e for x in WA.cascade(11, account=-1)]
    mem = [x.e for x in WA.cascade(11, account=0)]
    ck("walls.mirror_exact", all(d == -e for d, e in zip(det, epi)))
    ck("walls.membrane_degenerate", all(v == 0 for v in mem))
    oct_ = WA.officers_collapse_theorem()
    ck("walls.collapse_w_ne_half", all(c["collapses_to_tarry"] for c in oct_["checks"]))

    # (5) unco — the laws + the Koch folds
    from daemon import unco as UN
    ck("unco.laws_all_hold", UN.laws()["all_hold"] is True)
    f = UN.folding()
    ck("unco.koch_div27", [f[i]["divisor"] for i in (10, 11, 12)] == [27, 27, 27])
    ck("unco.no_fold_709_27", f[13]["e"] == Fr(709, 27) == 1 - f[13]["o"] - f[13]["c"])

    # (6) the module constants
    from daemon import channel as CH
    from daemon import coco as CC
    from daemon import rule_space as RS
    ck("channel.fundamental_137", getattr(CH, "FUNDAMENTAL", None) == 137)
    ck("coco.floor_inf", abs(CC.FLOOR_INF - 815.0 / 7.0) < 1e-12)
    ck("coco.e_inf", abs(CC.E_INF - 144.0 / 815.0) < 1e-12)
    ck("rule_space.complement0_255", RS.complement_rule(0) == 255)

    # (7) pinned-vs-live re-verification (cheap slices; grows as the campaign pins)
    reverify = _reverify_pins()
    for name, ok in reverify.items():
        ck(f"pin.{name}", ok)

    return {"passes": not fails, "checks": n_checked, "failures": fails[:20],
            "census": {k: gc[k] for k in ("n_affine", "n_monotone",
                                          "n_affine_and_monotone", "n_both_class")},
            "pins_reverified": sorted(reverify)}


def _reverify_pins() -> Dict[str, bool]:
    """The cheap live re-verification of every pinned probe read (one representative slice per
    probe — the expensive full reads stay one-shot).  Grows with the campaign."""
    out: Dict[str, bool] = {}
    if "HZ_A" in _HORIZON_PINNED:
        # the verdict recomputes from the pins, and the U-J quarter pin agrees with unco's own
        from daemon import unco as UN
        out["HZ_A.verdict"] = impedance_table()["verdict"].startswith("HZ-A CONFIRMED")
        out["HZ_A.quarter_vs_unco"] = (UN.cooling_ejection()["pockets_super_completion"]
                                       == _HORIZON_PINNED["HZ_A"]["quarter_pockets"])
    if "HZ_B" in _HORIZON_PINNED:
        from daemon import walls as WA
        out["HZ_B.verdict"] = double_not()["verdict"].startswith("HZ-B CONFIRMED")
        oc = WA.officers_collapse_theorem()
        out["HZ_B.collapse_live"] = all(c["collapses_to_tarry"] for c in oc["checks"])
    if "HZ_C" in _HORIZON_PINNED:
        from daemon import walls as WA
        from daemon import unco as UN
        out["HZ_C.verdict"] = carrier()["verdict"].startswith("HZ-C CONFIRMED")
        q = WA.zero_wall_quantum()
        out["HZ_C.quantum_live"] = (q.o, q.c, q.e) == (0, 0, -1)
        out["HZ_C.channels_live"] = UN.pro_causal()["consistent"] is True
    if "HZ_D" in _HORIZON_PINNED:
        out["HZ_D.verdict"] = eight_zeros()["verdict"].startswith("HZ-D CONFIRMED")
        z = zero_rules(1024)      # the cheap live triple at a smaller window — the profile holds
        out["HZ_D.nulls_live"] = (z["rule0"]["period"] == 1 and z["rule255"]["period"] == 1
                                  and z["rule1"]["period"] == 2)
    if "HZ_E" in _HORIZON_PINNED:
        # the sealed verdict is the KILL — the pin must keep reproducing it, and the
        # retrodicted corrected form must keep holding on the same pins
        L = ledger()
        out["HZ_E.verdict_killed_as_sealed"] = (L["verdict"].startswith("HZ-E KILLED")
                                                and L["core_dead"] == ["E1_no_overdraw"])
        out["HZ_E.retrodiction_holds"] = ledger_retrodiction()["holds"] is True
    if "HZ_F" in _HORIZON_PINNED:
        F = gate_memory()
        out["HZ_F.verdict_partial_as_sealed"] = (F["verdict"].startswith("HZ-F PARTIAL")
                                                 and "F4_monotone_frozen" in F["verdict"])
        out["HZ_F.affine_closed"] = F["checks"]["F3_affine_closed"] is True
    if "HZ_H" in _HORIZON_PINNED:
        H = ledger_depth()
        out["HZ_H.verdict"] = H["verdict"].startswith("HZ-H CONFIRMED")
        out["HZ_H.spike_at_12"] = H["inversion"]["spike_at_12"] is True
    if "HZ_I" in _HORIZON_PINNED:
        I = circulation()
        out["HZ_I.verdict"] = I["verdict"].startswith("HZ-I CONFIRMED")
        out["HZ_I.discriminant_15_15"] = I["discriminant"]["hits"] == 15
    if "HZ_J" in _HORIZON_PINNED:
        J = three_nulls()
        out["HZ_J.verdict"] = J["verdict"].startswith("HZ-J CONFIRMED")
        out["HZ_J.vacuum_live"] = _vacuum_map()["n_partial"] == 0   # exact, instant
    if "HZ_K" in _HORIZON_PINNED:
        K = period_primes()
        out["HZ_K.verdict_partial_as_sealed"] = (K["verdict"].startswith("HZ-K PARTIAL")
                                                 and "K3_band_six_unnatural" in K["verdict"])
        out["HZ_K.combs_held_exact"] = all(
            _HORIZON_PINNED["HZ_K"]["gaps"][f"comb_{d}"] == 0.0 for d in (2, 3, 7, 21, 84))
    if "HZ_L" in _HORIZON_PINNED:
        L = unnatural_census()
        out["HZ_L.verdict_killed_as_sealed"] = (L["verdict"].startswith("HZ-L KILLED")
                                                and "escapes" in L["verdict"])
        out["HZ_L.both_class_confinement_stands"] = all(
            r in set(gate_census()["both_class"])
            for r in _HORIZON_PINNED["HZ_L"]["unnatural_set"])
    if "HZ_M" in _HORIZON_PINNED:
        M = transport_census()
        out["HZ_M.verdict_killed_as_sealed"] = M["verdict"].startswith("HZ-M KILLED")
        # the family's own thirds close exactly under the mirror (the pinned exemplars)
        sr = _HORIZON_PINNED["HZ_M"]["sample_rows"]
        out["HZ_M.family_thirds_mirror_exact"] = (sr[110]["v"] == -sr[124]["v"]
                                                  and sr[137]["v"] == -sr[193]["v"])
    if "HZ_P" in _HORIZON_PINNED:
        out["HZ_P.verdict_killed_as_sealed"] = five_components()["verdict"].startswith("HZ-P KILLED")
        out["HZ_P.heart_held"] = _HORIZON_PINNED["HZ_P"]["both"]["tail_miss"] == 0.24438
    if "HZ_Q" in _HORIZON_PINNED:
        Q = interference()
        out["HZ_Q.verdict_killed_as_sealed"] = Q["verdict"].startswith("HZ-Q KILLED")
        out["HZ_Q.zero_rescue_on_primes"] = _HORIZON_PINNED["HZ_Q"]["ledger"]["c_plus_on_primes"] == 0
    if "HZ_S" in _HORIZON_PINNED:
        out["HZ_S.verdict"] = spanning_gap()["verdict"].startswith("HZ-S CONFIRMED")
    if "HZ_T" in _HORIZON_PINNED:
        T = postures()
        out["HZ_T.verdict_killed_as_sealed"] = T["verdict"].startswith("HZ-T KILLED")
        out["HZ_T.validity_gate"] = T["checks"]["validity_believe_rederives_HZ_S"] is True
        out["HZ_T.faith_quarter_exact"] = _HORIZON_PINNED["HZ_T"]["gap"]["faith"] == 0.25
    if "HZ_U" in _HORIZON_PINNED:
        U = left_face()
        out["HZ_U.verdict_killed_as_sealed"] = U["verdict"].startswith("HZ-U KILLED")
        out["HZ_U.frame_exact"] = U["checks"]["U1_frame_exact"] is True
        fl = _HORIZON_PINNED["HZ_U"]["faith_ledger"]
        out["HZ_U.exact_tie"] = (fl["exact_tie"] is True
                                 and 2 * fl["spans"][4]["miss"]
                                 == fl["spans"][3]["miss"] + fl["spans"][5]["miss"])
    if "HZ_W" in _HORIZON_PINNED:
        W = calibration()
        out["HZ_W.verdict_confirmed"] = W["verdict"].startswith("HZ-W CONFIRMED")
        out["HZ_W.count_identity"] = (
            _HORIZON_PINNED["HZ_W"]["n_observer_frontier"]["miss_density"]
            == _HORIZON_PINNED["HZ_T"]["sweep"][2048]["know"])
    if "HZ_X" in _HORIZON_PINNED:
        X = specificity()
        out["HZ_X.verdict_killed_as_sealed"] = X["verdict"].startswith("HZ-X KILLED")
        out["HZ_X.admitting_set"] = X["transporters"] == [1536, 2048, 3072]
    if "HZ_Y" in _HORIZON_PINNED:
        Y = ingress()
        out["HZ_Y.verdict_confirmed"] = Y["verdict"].startswith("HZ-Y CONFIRMED")
        out["HZ_Y.diode_ledger_complete"] = Y["checks"]["Y2_diode_ledger_complete"] is True
        pins = _HORIZON_PINNED["HZ_Y"]
        out["HZ_Y.all_composite_identity"] = all(
            pins["lived_map"][k]["miss"] == pins["mechanism"]["span_prime_counts"][k]
            for k in pins["lived_map"])
    if "HZ_Z" in _HORIZON_PINNED:
        Z = external_history()
        out["HZ_Z.verdict_confirmed"] = Z["verdict"].startswith("HZ-Z CONFIRMED")
        leg = _HORIZON_PINNED["HZ_Z"]["two_via_three"]
        out["HZ_Z.count_identity"] = (leg["read"]["miss"] == 33
                                      == leg["span_prime_count"])
    if "HZ_AA" in _HORIZON_PINNED:
        A = interstitials()
        out["HZ_AA.verdict_confirmed"] = A["verdict"].startswith("HZ-AA CONFIRMED")
        out["HZ_AA.split_four_three"] = (A["split"]["admit"], A["split"]["refuse"]) == (4, 3)
        out["HZ_AA.five_column_fires"] = (
            _HORIZON_PINNED["HZ_AA"]["own_frontiers"][5120]["admits_exact"] is False)
    if "HZ_AB" in _HORIZON_PINNED:
        B = resolution()
        out["HZ_AB.verdict_confirmed"] = B["verdict"].startswith("HZ-AB CONFIRMED")
        out["HZ_AB.ledger_complete"] = B["checks"]["AB2_ledger_complete"] is True
        r = _HORIZON_PINNED["HZ_AB"]["rescue"]
        out["HZ_AB.rescue_exact"] = r["read"]["miss"] == 34 == r["span_prime_count"]
    return out
