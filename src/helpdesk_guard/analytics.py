"""PM Threshold Trade-Off Simulator using historical support ticket logs."""

from __future__ import annotations

import csv
from pathlib import Path

from helpdesk_guard.engine import KnowledgeBase, respond_to_query

HUMAN_TICKET_COST_USD = 4.50
AI_RESOLUTION_COST_USD = 0.02
WRONG_ANSWER_PENALTY_USD = 12.00


def load_support_logs(csv_path: str | Path) -> list[dict]:
    """Load labeled support ticket logs from CSV."""
    with open(csv_path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def evaluate_threshold(
    kb: KnowledgeBase,
    logs: list[dict],
    threshold: float,
    monthly_ticket_volume: int = 5000,
) -> dict:
    """Measure deflection, wrong-answer risk, escalation, and net savings at one threshold."""
    total = len(logs)
    auto_resolved = 0
    correct_auto = 0
    wrong_auto = 0
    escalated = 0
    blocked = 0

    for idx, row in enumerate(logs, start=1):
        resp = respond_to_query(
            kb,
            row["customer_query"],
            confidence_threshold=threshold,
            ticket_counter=2000 + idx,
        )
        answerable = row["ground_truth_answerable"].lower() == "true"
        expected_doc = row["ground_truth_doc"]

        if resp.status == "AUTO_RESOLVED":
            auto_resolved += 1
            cited_docs = {c["doc_name"] for c in resp.citations}
            if answerable and expected_doc in cited_docs:
                correct_auto += 1
            else:
                wrong_auto += 1
        elif resp.status == "HUMAN_HANDOFF":
            escalated += 1
        else:
            blocked += 1

    deflection_rate = round((auto_resolved / total) * 100, 1) if total else 0.0
    wrong_answer_rate = round((wrong_auto / total) * 100, 1) if total else 0.0
    escalation_rate = round((escalated / total) * 100, 1) if total else 0.0

    # Net monthly savings relative to 100% human support baseline
    scale = monthly_ticket_volume / max(total, 1)
    baseline_cost = monthly_ticket_volume * HUMAN_TICKET_COST_USD
    ai_cost = (auto_resolved * AI_RESOLUTION_COST_USD + wrong_auto * WRONG_ANSWER_PENALTY_USD) * scale
    human_cost = (escalated + blocked) * HUMAN_TICKET_COST_USD * scale
    net_savings = round(baseline_cost - (ai_cost + human_cost), 2)

    return {
        "threshold": round(threshold, 2),
        "total_tickets": total,
        "auto_resolved": auto_resolved,
        "correct_auto": correct_auto,
        "wrong_auto": wrong_auto,
        "escalated": escalated,
        "blocked": blocked,
        "deflection_rate_pct": deflection_rate,
        "wrong_answer_rate_pct": wrong_answer_rate,
        "escalation_rate_pct": escalation_rate,
        "projected_monthly_savings_usd": net_savings,
    }


def sweep_thresholds(
    kb: KnowledgeBase,
    logs_csv_path: str | Path,
    thresholds: list[float] | None = None,
    monthly_ticket_volume: int = 5000,
) -> list[dict]:
    """Sweep confidence thresholds so PMs can pick the optimal accuracy/deflection point."""
    logs = load_support_logs(logs_csv_path)
    if thresholds is None:
        thresholds = [round(0.15 + 0.05 * i, 2) for i in range(11)]
    return [evaluate_threshold(kb, logs, t, monthly_ticket_volume) for t in thresholds]
