import json
import sys
from pathlib import Path

from app.config import ROOT, build_run_config
from app.evals.scoring import score_result
from app.graph import build_graph
from app.state import IncidentState

EVAL_DATASET = ROOT / "evals" / "incidents.jsonl"


def load_cases() -> list[dict]:
    cases: list[dict] = []
    with EVAL_DATASET.open() as handle:
        for line in handle:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def run_evals() -> list[dict]:
    graph = build_graph()
    rows: list[dict] = []

    for case in load_cases():
        state: IncidentState = {
            "incident_text": case["incident_text"],
            "environment": case.get("environment", "unknown"),
        }
        if case.get("service_hint"):
            state["service_hint"] = case["service_hint"]

        config = build_run_config(
            case.get("environment", "unknown"),
            case.get("service_hint"),
            case_id=case["id"],
        )
        result = graph.invoke(state, config=config)
        scores = score_result(result, case)
        rows.append({"case": case, "result": result, "scores": scores})

    return rows


def _mark(passed: bool) -> str:
    return "PASS" if passed else "FAIL"


def print_report(rows: list[dict]) -> None:
    header = (
        f"{'id':<28} {'type':^6} {'sev':^6} {'appr':^6} "
        f"{'tools':^6} {'keywords':>10}"
    )
    print(header)
    print("-" * len(header))

    totals = {
        "incident_type_match": 0,
        "severity_match": 0,
        "approval_match": 0,
        "tools_match": 0,
        "keyword_coverage": 0.0,
    }

    for row in rows:
        case = row["case"]
        scores = row["scores"]
        totals["incident_type_match"] += int(scores["incident_type_match"])
        totals["severity_match"] += int(scores["severity_match"])
        totals["approval_match"] += int(scores["approval_match"])
        totals["tools_match"] += int(scores["tools_match"])
        totals["keyword_coverage"] += scores["keyword_coverage"]

        print(
            f"{case['id']:<28} "
            f"{_mark(scores['incident_type_match']):^6} "
            f"{_mark(scores['severity_match']):^6} "
            f"{_mark(scores['approval_match']):^6} "
            f"{_mark(scores['tools_match']):^6} "
            f"{scores['keyword_coverage']:>9.0%}"
        )

    count = len(rows)
    print()
    print("Aggregate:")
    print(f"  incident_type_match: {totals['incident_type_match']}/{count}")
    print(f"  severity_match:      {totals['severity_match']}/{count}")
    print(f"  approval_match:      {totals['approval_match']}/{count}")
    print(f"  tools_match:         {totals['tools_match']}/{count}")
    print(
        f"  mean keyword_coverage: "
        f"{totals['keyword_coverage'] / count:.0%}"
    )


def main() -> None:
    if not EVAL_DATASET.exists():
        print(f"Eval dataset not found: {EVAL_DATASET}", file=sys.stderr)
        sys.exit(1)

    rows = run_evals()
    print_report(rows)


if __name__ == "__main__":
    main()
