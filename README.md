# PQ-TLS Lab

An interactive TLS 1.3 handshake simulator and PQC performance exploration starter project.

## What this project does

- Walks through the TLS 1.3 full handshake message-by-message.
- Lets you select classical/PQ KEM and signature families.
- Compares C, Python, Rust and Go **simulation adapters**.
- Reports estimated stage timings, handshake duration, message sizes and relative overhead.
- Exports benchmark results as JSON.

## Scientific accuracy

The first version is a **protocol and performance-model simulator**, not a real TLS endpoint.
The timings are model estimates calibrated by configurable algorithm/backend profiles. They are
not measurements of ML-KEM, ML-DSA, Falcon, SLH-DSA, OpenSSL, or a network handshake.
The adapter sources demonstrate a common interface in four languages. Replace the model
functions with native cryptographic calls to turn this into a real benchmark.

A real TLS 1.3 integration should use a compatible OpenSSL 3.x build and oqs-provider (or
another maintained implementation), and should record actual `s_client`/`s_server` handshake
measurements separately from primitive-operation microbenchmarks. Algorithm availability
depends on provider/build versions.

## Architecture

```text
Browser UI (static HTML/CSS/JS)
          |
          | POST /api/simulate
          v
FastAPI controller (Python)
          |
          +---- Python model adapter (working default)
          +---- C model adapter
          +---- Go model adapter
          +---- Rust model adapter
```

## Run locally

Requirements: Python 3.10+

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`.

The Python adapter is enabled by default. To build the other adapters:

```bash
# C (requires a C compiler)
cc -O2 adapters/c/main.c -o adapters/c/pq_tls_c

# Go
cd adapters/go && go build -o pq_tls_go .

# Rust
cd adapters/rust && cargo build --release
```

Set adapter paths before starting the API if you want to use compiled adapters:

```bash
export PQTLS_C_BIN="$PWD/../adapters/c/pq_tls_c"
export PQTLS_GO_BIN="$PWD/../adapters/go/pq_tls_go"
export PQTLS_RUST_BIN="$PWD/../adapters/rust/target/release/pq-tls-rust"
```

The C/Go/Rust adapters implement the same illustrative model interface. They are not yet
cryptographic implementations. If a compiled adapter is missing, the API returns a clear error.

## API

- `GET /api/health`
- `GET /api/config`
- `POST /api/simulate`

Example request:

```json
{
  "backend": "python",
  "kem": "ML-KEM-768",
  "signature": "ML-DSA-65",
  "iterations": 20,
  "network_rtt_ms": 20,
  "include_application_data": true
}
```

## Metrics

- KEM key generation, encapsulation and decapsulation estimates
- Signature generation and verification estimates
- ClientHello / ServerHello and certificate-flight overhead
- Estimated end-to-end handshake time = modelled crypto + configured network RTT contribution
- Public-key, ciphertext, signature and certificate payload estimates

The app labels model-derived values as estimates. Do not use them as experimental results in a
paper without replacing the model with real implementations and documenting hardware/software.

## Free deployment

### Recommended: Render (API + static frontend served by FastAPI)
1. Push this repository to GitHub.
2. Create a new Render Web Service from the repository.
3. Build command: `pip install -r backend/requirements.txt`
4. Start command: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
5. The FastAPI app serves the frontend from `../frontend`.

Free hosting availability, sleep behaviour and resource limits can change. For a static-only
frontend, GitHub Pages is another option, but the API must be hosted separately.

## Suggested research-grade next steps

1. Add a real TLS 1.3 mode backed by OpenSSL + oqs-provider.
2. Record TLS library/provider versions and negotiated group/signature algorithms.
3. Separate primitive microbenchmarks from full network handshake measurements.
4. Run repeated trials, report median/p95/stddev, and pin CPU frequency/environment where possible.
5. Add hybrid groups and hybrid certificate/signature configurations only where the TLS stack
   actually supports them.
6. Capture packet traces and calculate handshake bytes from observed TLS records.
