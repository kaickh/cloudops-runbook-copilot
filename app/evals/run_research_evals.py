"""Opt-in evals for the deep-research agent.

Runs live (Tavily + LLM calls), so it is separate from the fast incident evals.
Invoke with `uv run python -m app.evals.run_research_evals`.
"""

import json
import sys

from app.config import ROOT, build_run_config
from app.evals.scoring import score_research_result
from app.research.runner import build_research_result, run_research

EVAL_DATASET = ROOT / "evals" / "research.jsonl"


def load_cases() -> list[dict]:
    cases: list[dict] = []
    with EVAL_DATASET.open() as handle:
        for line in handle:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def run_research_evals() -> list[dict]:
    rows: list[dict] = []
    for case in load_cases():
        config = build_run_config("research", None, case_id=case["id"])
        result = run_research(case["question"], config=config)
        scored = score_research_result(build_research_result(result), case)
        rows.append({"case": case, "scores": scored})
    return rows


def print_report(rows: list[dict]) -> None:
    header = f"{'id':<18} {'sources':>8} {'enough':>7} {'terms':>6} {'cites':>6}"
    print(header)
    print("-" * len(header))
    for row in rows:
        s = row["scores"]
        print(
            f"{row['case']['id']:<18} "
            f"{s['source_count']:>8} "
            f"{('PASS' if s['enough_sources'] else 'FAIL'):>7} "
            f"{s['term_coverage']:>5.0%} "
            f"{('yes' if s['has_citations'] else 'no'):>6}"
        )


def main() -> None:
    if not EVAL_DATASET.exists():
        print(f"Eval dataset not found: {EVAL_DATASET}", file=sys.stderr)
        sys.exit(1)
    print_report(run_research_evals())


if __name__ == "__main__":
    main()
