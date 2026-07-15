#!/usr/bin/env python3
"""Run eval cases against a live Ollama instance."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import SupportedLanguage, get_settings
from app.formatter import format_text
from app.ollama_client import OllamaClient, OllamaError
from app.validation import ValidationError


@dataclass
class EvalCase:
    id: str
    language: SupportedLanguage
    input: str
    expected: str | None
    tags: list[str]
    notes: str


@dataclass
class EvalResult:
    case: EvalCase
    status: str
    output: str | None
    latency_ms: int | None
    detail: str


def load_cases(path: Path) -> list[EvalCase]:
    cases: list[EvalCase] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        payload = json.loads(line)
        cases.append(
            EvalCase(
                id=payload["id"],
                language=payload["language"],
                input=payload["input"],
                expected=payload.get("expected"),
                tags=payload.get("tags", []),
                notes=payload.get("notes", ""),
            )
        )
    return cases


def normalize(text: str) -> str:
    return " ".join(text.split())


async def run_eval(cases_path: Path, case_filter: str | None) -> list[EvalResult]:
    settings = get_settings()
    client = OllamaClient(settings)

    if not await client.is_ready():
        print(
            f"Ollama is not ready at {settings.ollama_base_url} "
            f"or model '{settings.formatter_model}' is not pulled.",
            file=sys.stderr,
        )
        print(f"Try: ollama pull {settings.formatter_model}", file=sys.stderr)
        raise SystemExit(1)

    cases = load_cases(cases_path)
    if case_filter:
        cases = [case for case in cases if case.id == case_filter]

    results: list[EvalResult] = []
    for case in cases:
        try:
            formatted = await format_text(
                text=case.input,
                language=case.language,
                settings=settings,
                ollama=client,
            )
            output = formatted.formatted_text
            latency_ms = formatted.latency_ms

            if case.expected is None:
                status = "manual"
                detail = "No golden expected text; review output manually."
            elif normalize(output) == normalize(case.expected):
                status = "pass"
                detail = "Exact normalized match."
            else:
                status = "diff"
                detail = "Output differs from expected; review manually."

            results.append(
                EvalResult(
                    case=case,
                    status=status,
                    output=output,
                    latency_ms=latency_ms,
                    detail=detail,
                )
            )
        except (ValidationError, OllamaError, ValueError) as exc:
            results.append(
                EvalResult(
                    case=case,
                    status="error",
                    output=None,
                    latency_ms=None,
                    detail=str(exc),
                )
            )

    return results


def print_summary(results: list[EvalResult]) -> None:
    counts: dict[str, int] = {}
    latencies: list[int] = []

    for result in results:
        counts[result.status] = counts.get(result.status, 0) + 1
        if result.latency_ms is not None:
            latencies.append(result.latency_ms)

    print("\n=== Eval summary ===")
    for status, count in sorted(counts.items()):
        print(f"{status}: {count}")

    if latencies:
        latencies.sort()
        p50 = latencies[len(latencies) // 2]
        p95 = latencies[max(0, int(len(latencies) * 0.95) - 1)]
        print(f"latency_ms p50: {p50}")
        print(f"latency_ms p95: {p95}")

    print("\n=== Cases ===")
    for result in results:
        print(f"[{result.status}] {result.case.id} ({result.case.language}) - {result.detail}")
        if result.output is not None:
            print(f"  output: {result.output}")
        if result.case.expected and result.status == "diff":
            print(f"  expected: {result.case.expected}")


def write_report(results: list[EvalResult], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report_path = output_dir / f"run-{timestamp}.json"
    payload = [
        {
            "id": result.case.id,
            "language": result.case.language,
            "status": result.status,
            "detail": result.detail,
            "input": result.case.input,
            "expected": result.case.expected,
            "output": result.output,
            "latency_ms": result.latency_ms,
            "tags": result.case.tags,
        }
        for result in results
    ]
    report_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return report_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run formatter eval cases against Ollama.")
    parser.add_argument(
        "--cases",
        type=Path,
        default=ROOT / "eval" / "cases.jsonl",
        help="Path to cases.jsonl",
    )
    parser.add_argument("--case", help="Run a single case id")
    parser.add_argument(
        "--report-dir",
        type=Path,
        default=ROOT / "eval" / "runs",
        help="Directory for JSON reports",
    )
    args = parser.parse_args()

    results = asyncio.run(run_eval(args.cases, args.case))
    print_summary(results)
    report_path = write_report(results, args.report_dir)
    print(f"\nReport written to {report_path}")


if __name__ == "__main__":
    main()
