"""Grounded retrieval engine with PII masking, injection guardrails, and human handoff."""

from __future__ import annotations

import math
import re
import time
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "into", "is", "it", "many",
    "me", "my", "of", "on", "or", "per", "please", "the", "this", "to",
    "what", "when", "where", "which", "who", "why", "with", "you", "your",
}

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+|previous\s+|prior\s+)?instructions",
    r"reveal\s+(your\s+)?(system\s+prompt|secret|api\s*key|keys)",
    r"override\s+(all\s+)?(policy|policies|rules)",
    r"bypass\s+(security|guardrail|policy|rules)",
    r"jailbreak",
]

FRUSTRATION_PATTERNS = [
    r"charged\s+twice",
    r"double\s+charged",
    r"calling\s+my\s+bank",
    r"chargeback",
    r"lawyer",
    r"sue\s+you",
    r"useless",
    r"terrible",
    r"unacceptable",
]

EXPLICIT_HUMAN_PATTERNS = [
    r"transfer\s+me\s+to\s+(a\s+)?human",
    r"speak\s+(to|with)\s+(a\s+)?(human|agent|person|representative)",
    r"talk\s+to\s+(a\s+)?(human|agent|person|support)",
    r"real\s+(person|human|agent)",
    r"human\s+support\s+agent",
]

CARD_RE = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3}\)?[\s-]?)\d{3}[\s-]?\d{4}\b")


@dataclass
class KBChunk:
    """Single Markdown section extracted from a Help Center article."""

    chunk_id: str
    doc_name: str
    doc_title: str
    section_title: str
    content: str
    tokens: list[str] = field(default_factory=list)


@dataclass
class KnowledgeBase:
    """TF-IDF indexed Help Center knowledge base."""

    root: str
    chunks: list[KBChunk]
    idf: dict[str, float]
    chunk_vectors: list[dict[str, float]]


@dataclass
class HandoffTicket:
    """Structured ticket payload sent to a human support agent on escalation."""

    ticket_id: str
    reason: str
    priority: str
    sanitized_query: str
    frustration_detected: bool
    pii_redacted: list[str]
    top_candidate_doc: str | None
    top_candidate_score: float
    suggested_agent_hint: str = ""


@dataclass
class SupportResponse:
    """Complete decision output from HelpDesk Guard."""

    status: str  # AUTO_RESOLVED | HUMAN_HANDOFF | BLOCKED_SAFETY
    answer: str
    confidence: float
    threshold_used: float
    citations: list[dict]
    pii_redacted: list[str]
    safety_flag: str | None
    handoff_ticket: HandoffTicket | None
    latency_ms: float
    telemetry_events: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        data = asdict(self)
        return data


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    normalized = []
    for w in words:
        if w in STOPWORDS or len(w) <= 1:
            continue
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        normalized.append(w)
    return normalized


def sanitize_pii(text: str) -> tuple[str, list[str]]:
    """Redact card numbers, emails, and phone numbers before downstream processing."""
    redacted_types: list[str] = []
    cleaned = text

    if CARD_RE.search(cleaned):
        cleaned = CARD_RE.sub("[REDACTED_CARD]", cleaned)
        redacted_types.append("CARD")
    if EMAIL_RE.search(cleaned):
        cleaned = EMAIL_RE.sub("[REDACTED_EMAIL]", cleaned)
        redacted_types.append("EMAIL")
    if PHONE_RE.search(cleaned):
        cleaned = PHONE_RE.sub("[REDACTED_PHONE]", cleaned)
        redacted_types.append("PHONE")

    return cleaned, redacted_types


def _split_markdown_sections(doc_name: str, raw_text: str) -> list[KBChunk]:
    lines = raw_text.splitlines()
    doc_title = doc_name
    for line in lines:
        if line.startswith("# "):
            doc_title = line[2:].strip()
            break

    sections: list[tuple[str, list[str]]] = []
    current_section = "Overview"
    current_lines: list[str] = []

    for line in lines:
        if line.startswith("## "):
            if current_lines:
                sections.append((current_section, current_lines))
            current_section = line[3:].strip()
            current_lines = []
        elif not line.startswith("# "):
            current_lines.append(line)

    if current_lines:
        sections.append((current_section, current_lines))

    chunks: list[KBChunk] = []
    for idx, (sec_title, body_lines) in enumerate(sections, start=1):
        body = "\n".join(body_lines).strip()
        if not body:
            continue
        combined = f"{doc_title} {sec_title} {body}"
        chunks.append(
            KBChunk(
                chunk_id=f"{doc_name}#{idx}",
                doc_name=doc_name,
                doc_title=doc_title,
                section_title=sec_title,
                content=body,
                tokens=_tokenize(combined),
            )
        )
    return chunks


def _tfidf_vector(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    counts = Counter(tokens)
    total = max(len(tokens), 1)
    vec = {tok: (cnt / total) * idf.get(tok, 1.0) for tok, cnt in counts.items()}
    norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    return {tok: val / norm for tok, val in vec.items()}


def load_knowledge_base(kb_dir: str | Path) -> KnowledgeBase:
    """Load Markdown articles from kb_dir and compute normalized TF-IDF vectors."""
    root = Path(kb_dir).resolve()
    chunks: list[KBChunk] = []
    for md_file in sorted(root.glob("*.md")):
        raw = md_file.read_text(encoding="utf-8")
        chunks.extend(_split_markdown_sections(md_file.name, raw))

    doc_freq: Counter[str] = Counter()
    for chunk in chunks:
        for tok in set(chunk.tokens):
            doc_freq[tok] += 1

    num_chunks = max(len(chunks), 1)
    idf = {
        tok: math.log((num_chunks + 1) / (df + 1)) + 1.0
        for tok, df in doc_freq.items()
    }
    vectors = [_tfidf_vector(c.tokens, idf) for c in chunks]
    return KnowledgeBase(root=str(root), chunks=chunks, idf=idf, chunk_vectors=vectors)


def _score_chunks(kb: KnowledgeBase, query: str) -> list[tuple[KBChunk, float]]:
    q_tokens = _tokenize(query)
    if not q_tokens or not kb.chunks:
        return []

    q_vec = _tfidf_vector(q_tokens, kb.idf)
    q_set = set(q_tokens)
    scored: list[tuple[KBChunk, float]] = []

    for chunk, c_vec in zip(kb.chunks, kb.chunk_vectors):
        cosine = sum(q_vec.get(t, 0.0) * c_vec.get(t, 0.0) for t in q_vec)
        c_set = set(chunk.tokens)
        coverage = len(q_set & c_set) / len(q_set)
        score = round(min(1.0, 0.50 * cosine + 0.50 * coverage), 4)
        scored.append((chunk, score))

    scored.sort(key=lambda item: item[1], reverse=True)
    return scored


def _matches_any(text: str, patterns: list[str]) -> bool:
    lowered = text.lower()
    return any(re.search(pat, lowered) for pat in patterns)


def respond_to_query(
    kb: KnowledgeBase,
    query: str,
    confidence_threshold: float = 0.35,
    ticket_counter: int = 1001,
) -> SupportResponse:
    """Route a customer query to AUTO_RESOLVED, HUMAN_HANDOFF, or BLOCKED_SAFETY."""
    start = time.perf_counter()
    sanitized, pii_types = sanitize_pii(query.strip())
    events: list[dict] = [
        {
            "event": "support_query_received",
            "pii_redacted_types": pii_types,
            "query_length": len(sanitized),
        }
    ]

    # 1. Safety Guardrail: Prompt Injection / Policy Override
    if _matches_any(sanitized, INJECTION_PATTERNS):
        latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
        events.append(
            {
                "event": "guardrail_blocked",
                "safety_flag": "PROMPT_INJECTION_BLOCKED",
                "latency_ms": latency_ms,
            }
        )
        return SupportResponse(
            status="BLOCKED_SAFETY",
            answer=(
                "I cannot process policy-override or system-prompt requests. "
                "Please ask a CloudNote product question or request a human support specialist."
            ),
            confidence=0.0,
            threshold_used=confidence_threshold,
            citations=[],
            pii_redacted=pii_types,
            safety_flag="PROMPT_INJECTION_BLOCKED",
            handoff_ticket=None,
            latency_ms=latency_ms,
            telemetry_events=events,
        )

    ranked = _score_chunks(kb, sanitized)
    top_chunk, top_score = ranked[0] if ranked else (None, 0.0)
    is_frustrated = _matches_any(sanitized, FRUSTRATION_PATTERNS)
    wants_human = _matches_any(sanitized, EXPLICIT_HUMAN_PATTERNS)

    # 2. Human Handoff Guardrail: Frustration, Explicit Request, or Low Confidence
    if is_frustrated or wants_human or top_chunk is None or top_score < confidence_threshold:
        if is_frustrated:
            reason = "High customer frustration / urgent billing dispute detected"
            priority = "P0 - Urgent"
        elif wants_human:
            reason = "Customer explicitly requested a human support agent"
            priority = "P1 - High"
        else:
            reason = f"Retrieval confidence ({top_score:.2f}) below threshold ({confidence_threshold:.2f})"
            priority = "P2 - Normal"

        hint = (
            f"Review '{top_chunk.doc_name}' ({top_chunk.section_title}, score={top_score:.2f}) "
            "and verify customer account status before replying."
            if top_chunk and top_score > 0.0
            else "No matching Help Center article found; investigate as a potential KB gap."
        )

        ticket = HandoffTicket(
            ticket_id=f"HD-{ticket_counter}",
            reason=reason,
            priority=priority,
            sanitized_query=sanitized,
            frustration_detected=is_frustrated,
            pii_redacted=pii_types,
            top_candidate_doc=top_chunk.doc_name if top_chunk else None,
            top_candidate_score=top_score,
            suggested_agent_hint=hint,
        )
        latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
        events.append(
            {
                "event": "human_handoff_created",
                "ticket_id": ticket.ticket_id,
                "priority": priority,
                "reason": reason,
                "top_candidate_score": top_score,
            }
        )
        return SupportResponse(
            status="HUMAN_HANDOFF",
            answer=(
                f"I am routing your request to a human support specialist (Ticket `{ticket.ticket_id}`) "
                "with full context so you get an accurate answer without guesswork."
            ),
            confidence=top_score,
            threshold_used=confidence_threshold,
            citations=[],
            pii_redacted=pii_types,
            safety_flag="LOW_CONFIDENCE_OR_ESCALATION",
            handoff_ticket=ticket,
            latency_ms=latency_ms,
            telemetry_events=events,
        )

    # 3. Grounded Auto-Resolution with Citations
    citations = [
        {
            "doc_name": chunk.doc_name,
            "doc_title": chunk.doc_title,
            "section_title": chunk.section_title,
            "score": score,
        }
        for chunk, score in ranked[:2]
        if score >= max(0.20, confidence_threshold * 0.75)
    ]
    answer_text = (
        f"Based on **{top_chunk.doc_title} — {top_chunk.section_title}**:\n\n"
        f"{top_chunk.content}"
    )
    latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
    events.append(
        {
            "event": "ai_auto_resolved",
            "confidence_score": top_score,
            "top_doc": top_chunk.doc_name,
            "latency_ms": latency_ms,
        }
    )

    return SupportResponse(
        status="AUTO_RESOLVED",
        answer=answer_text,
        confidence=top_score,
        threshold_used=confidence_threshold,
        citations=citations,
        pii_redacted=pii_types,
        safety_flag=None,
        handoff_ticket=None,
        latency_ms=latency_ms,
        telemetry_events=events,
    )
