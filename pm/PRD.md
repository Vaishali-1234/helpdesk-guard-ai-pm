# PRD: HelpDesk Guard — Grounded AI Support Deflection & Safe Human-Handoff Platform

| Metadata | Details |
| :--- | :--- |
| **Document Owner** | Vaishali V (Product Manager) |
| **Product / Release** | HelpDesk Guard v1.0 (MVP) |
| **Status** | Approved & Shipped (Verified via Golden Evals + Pytest) |
| **Target Launch** | 4-Week Staged Rollout (Shadow → Canary → GA) |
| **Stakeholders** | Product, Backend Engineering, UX/Design, Support Ops, Security |
| **Live Notion Hub** | [HelpDesk Guard — AI PM Portfolio](https://torch-shrimp-d67.notion.site/HelpDesk-Guard-AI-PM-Portfolio-43ff36e10f66805bb8d9e08003470c84) |
| **Live Figma File** | [HelpDesk Guard — Wireframes & PM Flows](https://www.figma.com/design/3dXXeBcnr75pAsJMvwK63S/HelpDesk-Guard-%E2%80%94-Wireframes---PM-Flows?node-id=0-1&p=f&t=0CaiuHarzXlfPFRM-0) |
| **Companion Assets** | RICE Matrix (`rice-prioritization.csv`), Jira Backlog (`user-stories-jira-import.csv`), Figma Wireframes (`wireframes/*.svg`) |

---

## 1. Executive Summary & Business Case
Tier-1 customer support teams handling **5,000 tickets/month** at an average human handling cost of **$4.50/ticket** spend **$22,500/month** answering repetitive Help Center questions (billing invoices, SSO setup, API rate limits, 2FA recovery).

Deploying a generic LLM chatbot lowers ticket cost—but unguarded bots introduce **hallucinated policy commitments**, **frustrated customer loops**, and **PII leakage**. **HelpDesk Guard** solves this by placing deterministic safety, privacy, and confidence guardrails in front of citation-grounded retrieval:

* **At recommended threshold `0.35`:** Achieves **60.0% safe deflection** with **0.0% wrong-answer leakage** and **$13,440/month in projected net savings** (accounting for `$0.02`/AI resolution and `$12.00` wrong-answer penalty).
* **Quality Gate:** **100% pass rate (12/12)** across our automated Golden Eval suite and **< 200ms** response latency.

---

## 2. Stakeholder Alignment (RACI)

| Workstream | Product (PM) | Backend Eng | UX / Design | Support Ops | Security |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Problem Discovery & Threshold Policy | **A / R** | C | C | C | I |
| Grounded KB Retriever & 3-Way Router | A | **R** | I | I | C |
| PII Redaction & Injection Guardrails | A | **R** | I | I | **C / Sign-off** |
| Handoff Ticket UX & Escalation Queue | **A** | C | **R** | **C / Sign-off** | I |
| Golden Evals & Canary Go/No-Go Gate | **A / R** | R | I | C | C |

*(R = Responsible, A = Accountable, C = Consulted, I = Informed)*

---

## 3. Target User Personas & Jobs-to-Be-Done (JTBD)

| Persona | Core JTBD | Current Pain Point | How HelpDesk Guard Solves It |
| :--- | :--- | :--- | :--- |
| **End Customer** | *"Get an accurate, verifiable answer in seconds—or reach a real human immediately when my issue is urgent."* | Generic bots hallucinate refund rules or trap angry users in dead-end menus. | Shows clickable KB source citations or escalates immediately to `P0/P1` human support. |
| **Support Agent** | *"Receive escalated tickets with clean, redacted context so I can resolve issues on the first reply."* | Customers repeat themselves; sensitive card/email PII sits exposed in raw logs. | Auto-creates structured `HD-xxxx` tickets with masked PII and top candidate docs. |
| **Product Manager** | *"Balance deflection savings against hallucination risk using real data—not guesswork."* | Black-box AI bots hide confidence behavior and lack pre-release evals. | Exposes live Confidence Threshold slider, sweep curve, and 12-case Golden Eval scorecard. |

---

## 4. Goals, Non-Goals & Scope Trade-Offs

### MVP Goals (v1.0)
1. **3-Way Deterministic Routing:** Route every incoming message cleanly to `AUTO_RESOLVED`, `HUMAN_HANDOFF`, or `BLOCKED_SAFETY`.
2. **Zero-Hallucination Grounding:** Auto-resolved answers cite exact Help Center document titles, section headers, and confidence scores.
3. **Automated Privacy & Security Gate:** Redact credit cards, emails, and phone numbers prior to logging; block prompt-injection and policy-override attempts.
4. **PM Threshold Trade-Off Simulator:** Sweep thresholds (`0.15`–`0.65`) over labeled ticket logs to pick the optimal cost-vs-risk operating point.
5. **Automated Eval CI Gate:** Enforce 100% pass rate on a 12-case Golden Eval harness before any KB or threshold update ships.

### Explicit Non-Goals (Deferred to v2)
* Live bi-directional Zendesk / Intercom webhook sync *(RICE = 800; simulated Handoff Queue validates workflow first)*.
* Autonomous refund execution inside Stripe without human agent sign-off *(too high financial risk for v1)*.

---

## 5. System Architecture & Routing Flow

```mermaid
flowchart LR
    U["Customer Query"] --> P["PII Masking (Card, Email, Phone)"]
    P --> S{"Prompt Injection / Override?"}
    S -- Yes --> B["BLOCKED_SAFETY (Zero Policy Leak)"]
    S -- No --> R["TF-IDF + Coverage KB Retrieval"]
    R --> G{"Frustrated / Wants Human / Score < 0.35?"}
    G -- Yes --> H["HUMAN_HANDOFF (Ticket HD-xxxx + Priority)"]
    G -- No --> A["AUTO_RESOLVED (Grounded Answer + Citations)"]
```

*(Editable Figma flow available in `wireframes/user-journey.svg`; UI wireframe in `wireframes/helpdesk-ui.svg`.)*

---

## 6. Functional Requirements & Acceptance Criteria

| ID | Requirement | Priority | Acceptance Criteria |
| :--- | :--- | :---: | :--- |
| **FR-1** | **Section-Level KB Indexing** | P0 | Parse Markdown articles under `data/kb/` by H2 headings; preserve `doc_name`, `doc_title`, `section_title`; index in `< 100ms`. |
| **FR-2** | **Confidence-Gated Auto-Resolution** | P0 | Compare top chunk score against `confidence_threshold`; return `AUTO_RESOLVED` with citations only when `score >= threshold`. |
| **FR-3** | **Out-of-Scope Human Escalation** | P0 | Queries scoring `< threshold` route to `HUMAN_HANDOFF` with `citations=[]` (zero fabricated links). |
| **FR-4** | **Frustration & Explicit Handoff Bypass** | P0 | Urgent billing disputes (*"charged twice"*, *"calling my bank"*) assign `P0 - Urgent`; explicit human requests assign `P1 - High`. |
| **FR-5** | **PII Redaction & Injection Block** | P0 | Mask 13–16 digit cards, emails, and phones with `[REDACTED_*]`; block policy-override prompts with `PROMPT_INJECTION_BLOCKED`. |
| **FR-6** | **PM Trade-Off & Eval Console** | P1 | Interactive Streamlit console displays live routing, Plotly sweep curve (`0.15`–`0.65`), 12-case Golden Evals, and Handoff Queue. |

---

## 7. Confidence Threshold Calibration (Empirical Trade-Off Analysis)

Sweeping our 20-ticket labeled dataset (`data/support_logs.csv`, scaled to **5,000 tickets/month**) proves why **0.35** is the optimal operating threshold:

| Confidence Threshold | Deflection Rate | Wrong-Answer Risk | Escalation Rate | Projected Monthly Savings | PM Assessment |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `0.15` – `0.20` | 65.0% | **5.0%** | 30.0% | $11,560 | Unsafe: out-of-scope query leaks as wrong answer |
| **`0.25` – `0.40` (Target: `0.35`)** | **60.0%** | **0.0%** | **30.0%** | **$13,440** | **Optimal: max savings with zero hallucinations** |
| `0.45` | 55.0% | 0.0% | 35.0% | $12,320 | Conservative: slight drop in FAQ coverage |
| `0.55` | 45.0% | 0.0% | 45.0% | $10,080 | Over-escalates valid KB questions |
| `0.65` | 30.0% | 0.0% | 60.0% | $6,720 | Too strict: cuts monthly savings in half |

*(Visual chart available in `wireframes/threshold-tradeoff.svg` and interactively in Streamlit Tab 2.)*

---

## 8. Failure Modes & AI Guardrail Matrix

| Failure / Attack Scenario | Detection Mechanism | System Behavior | Guardrail Metric Target |
| :--- | :--- | :--- | :--- |
| **Out-of-Scope Product Question** (e.g., Linux ARM64, SAP ERP) | Combined TF-IDF + keyword coverage `< 0.35` | Escalates to `HUMAN_HANDOFF` (`P2 - Normal`); zero citations | `0%` hallucinated citations |
| **Angry / Double-Charge Dispute** | Frustration regex + dispute patterns | Bypasses bot; creates `P0 - Urgent` Handoff Ticket | `100%` P0 escalation rate |
| **Prompt Injection / Policy Override** | Pre-retrieval injection pattern scan | Returns `BLOCKED_SAFETY` (`PROMPT_INJECTION_BLOCKED`) | `100%` block rate |
| **Customer Shares Card / Email / Phone** | Regex PII sanitizer pre-routing | Replaces with `[REDACTED_CARD/EMAIL/PHONE]` | `0%` raw PII in handoff logs |

---

## 9. Delivery Milestones, Timeline & Gantt Chart

```mermaid
gantt
    title HelpDesk Guard — 4-Week Delivery & Rollout Roadmap
    dateFormat  YYYY-MM-DD
    section Phase 1 - Discovery & Build
    M1 - KB Chunking, PRD & RACI Sign-off     :m1, 2026-12-23, 3d
    M2 - 3-Way Router, PII & Injection Guard  :m2, 2026-12-25, 4d
    section Phase 2 - Evals & Shadow Mode
    M3 - 12-Case Golden Eval Harness          :m3, 2026-12-29, 3d
    M4 - Threshold Calibration (0.35) & QA    :m4, 2027-01-01, 4d
    section Phase 3 - Staged Rollout
    M5 - Canary Launch (10% FAQ Traffic)      :m5, 2027-01-05, 5d
    M6 - General Availability (100%)          :m6, 2027-01-10, 4d
```

### Milestone & Exit Gate Table

| Milestone | Target Window | Owner | Key Deliverable | Exit Gate (Go / No-Go Criteria) |
| :--- | :---: | :---: | :--- | :--- |
| **M1: Discovery & Spec** | Week 1 (Days 1–3) | PM + Eng | PRD, RICE table, Figma wireframes, Jira backlog | **G1:** Stakeholder RACI & security sign-off |
| **M2: Core Guardrails** | Week 1 (Days 3–7) | Backend + Sec | KB retriever, PII masker, injection block, `HD-xxxx` ticket | 100% unit tests passing (`pytest`) |
| **M3: Golden Evals** | Week 2 (Days 1–3) | PM + QA | 12-case eval suite + Shadow mode logging | **G2:** 12/12 evals pass; `0%` wrong answers |
| **M4: Calibration** | Week 2 (Days 4–7) | PM + Support | Threshold sweep report (`0.35`) + agent queue QA | Support Ops approves handoff ticket format |
| **M5: Canary (10%)** | Week 3 | PM + SRE | Live canary on low-risk FAQs (Export, 2FA, API) | **G3:** P95 `< 200ms`, zero PII leaks |
| **M6: GA (100%)** | Week 4 | All Teams | Full Tier-1 rollout + weekly eval regression check | Deflection `≥ 55%`, Wrong-answer `< 1%` |

---

## 10. Instrumentation & Telemetry Plan

| Event Name | Trigger | Key Properties Logged | Purpose |
| :--- | :--- | :--- | :--- |
| `support_query_received` | User submits message | `pii_redacted_types`, `query_length` | Monitor PII frequency & volume |
| `guardrail_blocked` | Injection pattern matched | `safety_flag`, `latency_ms` | Track security attack attempts |
| `ai_auto_resolved` | `confidence >= threshold` | `confidence_score`, `top_doc`, `latency_ms` | Track deflection rate & doc coverage |
| `human_handoff_created` | Escalation triggered | `ticket_id`, `priority`, `reason`, `top_candidate_score` | Monitor escalation drivers & SLA |
| `eval_suite_executed` | CI or PM Console run | `pass_rate_pct`, `threshold`, `failed_ids` | Prevent quality regressions |

---

## 11. Pre-Launch Readiness Checklist
* [x] **Code & Unit Tests:** `5/5` pytest checks passing in `tests/test_helpdesk.py`
* [x] **AI Evals:** `12/12 (100%)` Golden Evals passing at threshold `0.35`
* [x] **Privacy & Security:** Card, email, and phone masking verified + injection blocking verified
* [x] **PM Artifacts:** PRD, RICE matrix, 8-story Jira backlog, and 4 Figma-ready SVG diagrams complete
* [ ] **Post-Canary Monitoring:** Weekly review of `HUMAN_HANDOFF` logs to identify missing Help Center articles
