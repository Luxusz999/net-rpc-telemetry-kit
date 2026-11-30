"""Small stdlib-only JSON-RPC latency probe with endpoint-redacted output."""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
import urllib.request
from typing import Callable


Opener = Callable[..., object]


def sample_latency(url: str, timeout: float, opener: Opener | None = None) -> float:
    request_body = json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": "eth_blockNumber", "params": []}
    ).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=request_body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    open_request = opener or urllib.request.urlopen
    started = time.perf_counter()
    with open_request(request, timeout=timeout) as response:  # type: ignore[attr-defined]
        payload = json.loads(response.read().decode("utf-8"))
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if not isinstance(payload, dict) or "error" in payload or "result" not in payload:
        raise RuntimeError("RPC response validation failed")
    if not isinstance(payload["result"], str) or not payload["result"].startswith("0x"):
        raise RuntimeError("RPC block quantity was invalid")
    return elapsed_ms


def percentile_95(values: list[float]) -> float:
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(0.95 * (len(ordered) - 1))))
    return ordered[index]


def summarize(values: list[float]) -> dict[str, float | int | str]:
    if not values:
        raise ValueError("at least one sample is required")
    adjacent = [abs(right - left) for left, right in zip(values, values[1:])]
    return {
        "method": "eth_blockNumber",
        "samples": len(values),
        "min_ms": round(min(values), 3),
        "median_ms": round(statistics.median(values), 3),
        "p95_ms": round(percentile_95(values), 3),
        "max_ms": round(max(values), 3),
        "mean_adjacent_jitter_ms": round(statistics.mean(adjacent), 3) if adjacent else 0.0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure JSON-RPC response latency without printing endpoint details")
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=4.0)
    args = parser.parse_args()
    if not 1 <= args.samples <= 50 or not 0.2 <= args.timeout <= 30:
        parser.error("samples must be 1..50 and timeout must be 0.2..30 seconds")

    endpoint = os.environ.get("RPC_URL", "http://localhost:8545")
    measurements: list[float] = []
    try:
        for _ in range(args.samples):
            measurements.append(sample_latency(endpoint, args.timeout))
    except Exception:
        print(json.dumps({"status": "error", "message": "RPC probe failed; endpoint details suppressed"}))
        return 1

    report = summarize(measurements)
    report["status"] = "ok"
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())