import io
import json
import unittest

from telemetry import sample_latency, summarize


class FakeResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self._payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self) -> bytes:
        return self._payload


class TelemetryTests(unittest.TestCase):
    def test_sample_parses_valid_rpc_response(self) -> None:
        def fake_opener(request, timeout):
            self.assertEqual(request.method, "POST")
            self.assertEqual(timeout, 1.0)
            return FakeResponse({"jsonrpc": "2.0", "id": 1, "result": "0x2a"})

        measured = sample_latency("http://localhost:8545", 1.0, fake_opener)
        self.assertGreaterEqual(measured, 0.0)

    def test_sample_rejects_rpc_error(self) -> None:
        def fake_opener(request, timeout):
            return FakeResponse({"jsonrpc": "2.0", "id": 1, "error": {"code": -1}})

        with self.assertRaises(RuntimeError):
            sample_latency("http://localhost:8545", 1.0, fake_opener)

    def test_summary_is_stable_and_contains_no_endpoint(self) -> None:
        result = summarize([10.0, 12.0, 11.0])
        self.assertEqual(result["samples"], 3)
        self.assertEqual(result["min_ms"], 10.0)
        self.assertNotIn("url", result)

    def test_empty_summary_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            summarize([])


if __name__ == "__main__":
    unittest.main()