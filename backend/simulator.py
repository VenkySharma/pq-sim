"""Transparent model-based TLS 1.3/PQC simulator. Values are estimates, not crypto timings."""
from statistics import median
from time import perf_counter_ns
from typing import Any

KEMS = {
    "X25519": {"keygen": 0.035, "encap": 0.040, "decap": 0.040, "pk": 32, "ct": 32},
    "ML-KEM-512": {"keygen": 0.080, "encap": 0.095, "decap": 0.090, "pk": 800, "ct": 768},
    "ML-KEM-768": {"keygen": 0.105, "encap": 0.120, "decap": 0.115, "pk": 1184, "ct": 1088},
    "ML-KEM-1024": {"keygen": 0.135, "encap": 0.150, "decap": 0.145, "pk": 1568, "ct": 1568},
}
SIGS = {
    "Ed25519": {"sign": 0.055, "verify": 0.095, "pk": 32, "sig": 64},
    "ML-DSA-44": {"sign": 0.42, "verify": 0.16, "pk": 1312, "sig": 2420},
    "ML-DSA-65": {"sign": 0.68, "verify": 0.25, "pk": 1952, "sig": 3309},
    "ML-DSA-87": {"sign": 0.95, "verify": 0.35, "pk": 2592, "sig": 4627},
    "Falcon-512": {"sign": 0.22, "verify": 0.08, "pk": 897, "sig": 666},
    "SLH-DSA-SHA2-128s": {"sign": 5.4, "verify": 0.18, "pk": 32, "sig": 7856},
}
BACKEND_FACTOR = {"python": 1.18, "c": 0.92, "rust": 0.94, "go": 1.00}

def run_simulation(cfg: dict[str, Any]) -> dict[str, Any]:
    kem = KEMS[cfg["kem"]]
    sig = SIGS[cfg["signature"]]
    factor = BACKEND_FACTOR[cfg["backend"]]
    n = cfg["iterations"]
    rtt = cfg["network_rtt_ms"]

    # Model values in milliseconds. Backend factors represent illustrative implementation overhead.
    stages = [
        ("ClientHello construction", 0.10 * factor, "Client"),
        ("KEM key generation / key-share preparation", kem["keygen"] * factor, "Client"),
        ("ClientHello transmission", rtt / 2, "Network"),
        ("ServerHello + KEM encapsulation", (0.12 + kem["encap"]) * factor, "Server"),
        ("ServerHello transmission", rtt / 2, "Network"),
        ("KEM decapsulation + shared-secret derivation", (kem["decap"] + 0.08) * factor, "Client"),
        ("Certificate construction", 0.18 * factor, "Server"),
        ("CertificateVerify signing", sig["sign"] * factor, "Server"),
        ("CertificateVerify verification", sig["verify"] * factor, "Client"),
        ("Finished MAC generation and verification", 0.09 * factor, "Both"),
    ]
    if cfg["include_application_data"]:
        stages.append(("First encrypted application record", 0.07 * factor, "Both"))

    # Use a measured local model-evaluation duration only as diagnostic; do not confuse it with handshake time.
    started = perf_counter_ns()
    per_stage = []
    for name, value, actor in stages:
        per_stage.append({"name": name, "actor": actor, "estimated_ms": round(value, 4)})
    model_eval_ms = (perf_counter_ns() - started) / 1_000_000

    crypto_ms = sum(x["estimated_ms"] for x in per_stage if x["actor"] != "Network")
    network_ms = sum(x["estimated_ms"] for x in per_stage if x["actor"] == "Network")
    handshake_ms = crypto_ms + network_ms
    # The repeated-trial distribution is a modelled distribution, not measured cryptographic execution.
    trials = [handshake_ms * (1 + ((i % 7) - 3) * 0.006) for i in range(n)]
    trials_sorted = sorted(trials)
    p95 = trials_sorted[min(len(trials_sorted)-1, int(0.95 * (len(trials_sorted)-1)))]

    cert_bytes = sig["pk"] + sig["sig"] + 900
    return {
        "mode": "simulation_estimate",
        "backend": cfg["backend"],
        "kem": cfg["kem"],
        "signature": cfg["signature"],
        "iterations": n,
        "stages": per_stage,
        "metrics": {
            "estimated_crypto_ms": round(crypto_ms, 4),
            "network_rtt_contribution_ms": round(network_ms, 4),
            "estimated_handshake_ms": round(handshake_ms, 4),
            "estimated_median_ms": round(median(trials), 4),
            "estimated_p95_ms": round(p95, 4),
            "model_evaluation_ms": round(model_eval_ms, 4),
            "public_key_bytes": kem["pk"] + sig["pk"],
            "kem_ciphertext_bytes": kem["ct"],
            "signature_bytes": sig["sig"],
            "estimated_certificate_flight_bytes": cert_bytes,
            "estimated_crypto_payload_bytes": kem["pk"] + kem["ct"] + sig["pk"] + sig["sig"],
        },
        "disclaimer": "All algorithm timings and payload totals are illustrative model estimates, not measured cryptographic or TLS wire results."
    }
