"""HelpDesk Guard: Grounded AI Support Deflection, Safety Guardrails & Human Handoff."""

from helpdesk_guard.ab_test import ABTestResult, evaluate_ab_experiment
from helpdesk_guard.analytics import evaluate_threshold, sweep_thresholds
from helpdesk_guard.engine import (
    HandoffTicket,
    KBChunk,
    KnowledgeBase,
    SupportResponse,
    load_knowledge_base,
    respond_to_query,
)
from helpdesk_guard.evals import run_golden_evals

__all__ = [
    "ABTestResult",
    "HandoffTicket",
    "KBChunk",
    "KnowledgeBase",
    "SupportResponse",
    "evaluate_ab_experiment",
    "evaluate_threshold",
    "load_knowledge_base",
    "respond_to_query",
    "run_golden_evals",
    "sweep_thresholds",
]
