# Network RPC Telemetry Kit

A small Python standard-library tool for measuring JSON-RPC request latency and adjacent-sample jitter. Reports intentionally exclude the configured endpoint.

## What it demonstrates

- Bounded sample counts and request timeouts.
- JSON-RPC response validation.
- Min, median, p95, max, and adjacent-sample jitter metrics.
- Endpoint-redacted output and generic failure messages.
- Unit tests that use a synthetic local response and do not contact a live service.

## Quick start

Requirements: Python 3.10 or newer and a reachable local EVM JSON-RPC service.

```bash
python -m unittest discover -s tests -v
RPC_URL=http://localhost:8545 python telemetry.py --samples 10 --timeout 4
```

Set `RPC_URL` in the process environment for your own test endpoint. Never put real credentials or endpoint values in source control. Output intentionally does not print the endpoint.

## Scope and limitations

This is a diagnostic sample, not a network performance certification. Measurements are affected by machine load, network conditions, provider policy, and sampling bias. It does not capture packet traces or guarantee failover behavior.

## License

MIT. See [LICENSE](LICENSE).