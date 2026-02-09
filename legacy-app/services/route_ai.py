from __future__ import annotations

import json
import os
import urllib.request
from typing import Any


def _rules_adjustment(context: dict) -> dict:
    distance_m = float(context.get("distance_m") or 0)
    cold_chain_type = str(context.get("cold_chain_type") or "")
    priority = str(context.get("priority") or "")

    speed_mps = 12.0
    if cold_chain_type in {"cold", "frozen"}:
        speed_mps += 1.5
    if priority in {"urgent", "express"}:
        speed_mps += 2.0
    if distance_m > 12_000:
        speed_mps += 1.0

    step_distance_m = 800.0
    if distance_m > 10_000:
        step_distance_m = 600.0
    if priority in {"urgent", "express"}:
        step_distance_m = min(step_distance_m, 500.0)

    return {
        "speed_mps": speed_mps,
        "step_distance_m": step_distance_m,
        "note": "规则引擎规划",
    }


def suggest_route_adjustment(context: dict) -> dict:
    mode = os.getenv("ROUTE_AI_MODE", "rules").lower()
    endpoint = os.getenv("ROUTE_AI_ENDPOINT", "").strip()

    if mode == "remote" and endpoint:
        payload = json.dumps(context).encode("utf-8")
        try:
            req = urllib.request.Request(
                endpoint,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, dict):
                    return data
        except Exception:
            pass

    return _rules_adjustment(context)
