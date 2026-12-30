from pathlib import Path
import json, os, subprocess
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from simulator import KEMS, SIGS, run_simulation

app = FastAPI(title="PQ-TLS Lab", version="0.1.0")
ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"

class SimulationRequest(BaseModel):
    backend: str = Field(default="python")
    kem: str = Field(default="ML-KEM-768")
    signature: str = Field(default="ML-DSA-65")
    iterations: int = Field(default=20, ge=1, le=10000)
    network_rtt_ms: float = Field(default=20, ge=0, le=2000)
    include_application_data: bool = True

@app.get("/api/health")
def health():
    return {"status": "ok", "project": "PQ-TLS Lab", "mode": "simulation_estimate"}

@app.get("/api/config")
def config():
    return {
        "kems": list(KEMS.keys()),
        "signatures": list(SIGS.keys()),
        "backends": ["python", "c", "rust", "go"],
        "default_mode": "simulation_estimate"
    }

@app.post("/api/simulate")
def simulate(req: SimulationRequest):
    if req.backend not in ("python", "c", "rust", "go"):
        raise HTTPException(400, "Unsupported backend")
    if req.kem not in KEMS or req.signature not in SIGS:
        raise HTTPException(400, "Unsupported algorithm selection")
    cfg = req.model_dump()
    if req.backend == "python":
        return run_simulation(cfg)

    env_names = {"c": "PQTLS_C_BIN", "go": "PQTLS_GO_BIN", "rust": "PQTLS_RUST_BIN"}
    default_paths = {
        "c": ROOT / "adapters/c/pq_tls_c",
        "go": ROOT / "adapters/go/pq_tls_go",
        "rust": ROOT / "adapters/rust/target/release/pq-tls-rust",
    }
    path = Path(os.environ.get(env_names[req.backend], str(default_paths[req.backend])))
    if not path.exists():
        raise HTTPException(501, f"{req.backend} adapter is not built. See README build instructions.")
    try:
        proc = subprocess.run([str(path)], input=json.dumps(cfg), text=True,
                              capture_output=True, timeout=20, check=True)
        return json.loads(proc.stdout)
    except Exception as exc:
        raise HTTPException(500, f"Adapter failed: {exc}")

app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")
