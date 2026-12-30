#!/usr/bin/env python3
"""Standalone JSON-in/JSON-out model adapter."""
import json, sys
sys.path.insert(0, "../../backend")
from simulator import run_simulation
print(json.dumps(run_simulation(json.load(sys.stdin))))
