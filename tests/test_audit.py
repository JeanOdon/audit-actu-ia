"""Tests unitaires du skill audit-actu-ia (sans réseau)."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_mistral_traces as amt  # noqa: E402

PRICING = json.loads((ROOT / "references" / "pricing.json").read_text(encoding="utf-8"))


def make_toy_record() -> dict:
    return {
        "record_id": "erdos-1__mistral-5-nano__offline-tools__a01",
        "competition": "erdos",
        "problem_id": "1",
        "model": "Mistral 5 Nano",
        "model_id": "mistral-5-nano",
        "mode": "offline_tools",
        "usage": {
            "input_tokens": 1000,
            "cached_input_tokens": 800,
            "uncached_input_tokens": 200,
            "output_tokens": 100,
            "reasoning_tokens": 40,
            "net_tokens": 300,
            "solver_output_tokens": 100,
            "solver_reasoning_tokens": 40,
            "net_tokens_is_upper_bound": False,
            "missing_cache_telemetry_calls": 0,
        },
        "model_output": {
            "num_solver_turns": 1,
            "segments": [
                {
                    "segment_index": 0,
                    "messages": [
                        {"role": "system", "text": "s", "thinking": None},
                        {"role": "assistant", "text": "a", "thinking": "t",
                         "usage": {"prompt_tokens": 1000, "cached_prompt_tokens": 800,
                                   "completion_tokens": 100, "reasoning_tokens": 40}},
                    ],
                }
            ],
            "final_response": "proof",
        },
        "evaluation": {
            "is_official": False,
            "score": None,
            "max_score": None,
            "proof_review_status": "accepted",
            "provenance_check_status": "not_recorded",
            "external_retrieval_detected": False,
        },
    }


def build_toy_release(base: Path, record: dict | None = None, eol: str = "\n") -> Path:
    record = record or make_toy_record()
    data_dir = base / "maths_traces"
    fpath = data_dir / "data" / "erdos" / "toy.jsonl"
    fpath.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record, ensure_ascii=False) + "\n"
    raw = text.replace("\n", eol).encode("utf-8")
    fpath.write_bytes(raw)
    lf = raw.replace(b"\r\n", b"\n")
    manifest = {
        "schema_version": "1.0",
        "total_records": 1,
        "files": [
            {
                "path": "data/erdos/toy.jsonl",
                "competition": "erdos",
                "model": "Mistral 5 Nano",
                "model_id": "mistral-5-nano",
                "mode": "offline_tools",
                "records": 1,
                "problems": ["1"],
                "bytes": len(lf),
                "sha256": hashlib.sha256(lf).hexdigest(),
                "usage_summary": {
                    "net_tokens": 300,
                    "net_tokens_lower_bound": 300,
                    "net_tokens_is_upper_bound": False,
                    "output_tokens": 100,
                },
                "evaluation_summary": {
                    "is_official": False,
                    "score": None,
                    "max_score": None,
                    "proof_reviews_accepted": 1,
                    "provenance_checks_clear": 0,
                    "cleared_both_checks": 0,
                },
            }
        ],
    }
    (data_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return data_dir


class TestHelpers(unittest.TestCase):
    def test_normalize_lf(self):
        self.assertEqual(amt.normalize_lf(b"a\r\nb\r\n"), b"a\nb\n")
        self.assertEqual(amt.normalize_lf(b"a\nb\n"), b"a\nb\n")

    def test_cost_usd_with_cache(self):
        price = PRICING["models"]["mistral-5-nano"]
        # 400k non caches * 0.105 + 600k caches * 0.0125 + 500k sortie * 0.30, par million
        self.assertAlmostEqual(amt.cost_usd(1_000_000, 600_000, 500_000, price), 0.1995, places=6)

    def test_cost_usd_never_negative_uncached(self):
        price = PRICING["models"]["mistral-5-nano"]
        self.assertEqual(amt.cost_usd(100, 200, 0, price), amt.cost_usd(200, 200, 0, price))


class TestAudit(unittest.TestCase):
    def test_toy_release_passes_and_writes_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            data_dir = build_toy_release(base)
            result = amt.audit(data_dir, PRICING)
            self.assertTrue(result["all_checks_ok"], result["mismatches"])
            self.assertEqual(result["release"]["total_records_computed"], 1)
            claim = next(c for c in result["claims"] if c["id"] == "erdos_nano_cost_under_threshold")
            self.assertEqual(claim["verdict"], "VERIFIED")
            self.assertAlmostEqual(claim["computed_usd"]["upper_bound"], 0.000061, places=9)
            self.assertAlmostEqual(claim["computed_usd"]["without_cache"], 0.000135, places=9)

            out = base / "out"
            amt.write_outputs(result, out)
            for name in ("summary.json", "rapport.md", "per_probleme.csv"):
                self.assertTrue((out / name).is_file(), name)
            report = (out / "rapport.md").read_text(encoding="utf-8")
            self.assertIn("VÉRIFIÉ", report)
            self.assertIn("Erdős", report)

    def test_crlf_clone_is_detected_but_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = build_toy_release(Path(tmp), eol="\r\n")
            result = amt.audit(data_dir, PRICING)
            self.assertTrue(result["all_checks_ok"], result["mismatches"])
            self.assertTrue(result["checks"]["crlf_normalization_needed_on_this_os"])
            self.assertFalse(result["integrity"][0]["raw_ok"])
            self.assertTrue(result["integrity"][0]["lf_ok"])

    def test_tampered_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = build_toy_release(Path(tmp))
            fpath = data_dir / "data" / "erdos" / "toy.jsonl"
            fpath.write_bytes(fpath.read_bytes().replace(b"proof", b"proof!"))
            result = amt.audit(data_dir, PRICING)
            self.assertFalse(result["checks"]["integrity_all_ok"])
            self.assertFalse(result["all_checks_ok"])

    def test_bad_token_arithmetic_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            rec = make_toy_record()
            rec["usage"]["net_tokens"] = 999
            data_dir = build_toy_release(Path(tmp), record=rec)
            result = amt.audit(data_dir, PRICING)
            self.assertFalse(result["checks"]["usage_arithmetic_ok"])
            self.assertFalse(result["all_checks_ok"])


if __name__ == "__main__":
    unittest.main()
