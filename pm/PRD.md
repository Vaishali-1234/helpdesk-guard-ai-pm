# PRD: HelpDesk Guard — Grounded AI Support Deflection & Human-Handoff

| Field | Details |
| :--- | :--- |
| **Author** | Vaishali V |
| **Product** | HelpDesk Guard (0-to-1 AI Support & Guardrail System) |
| **Status** | MVP Shipped & Evaluated |
| **Tools Used** | Notion (PRD), Figma (Wireframes), Jira / Linear (Sprint Backlog), Python + Streamlit + Plotly |

---

## 1. Problem Statement & Business Context
Growing SaaS teams face rising Tier-1 support volume (**~5,000 tickets/month** at ~$4.50/ticket). Deploying an unguarded LLM chatbot lowers ticket cost—but creates three severe risks:
1. **Hallucinated Policy Answers:** Inventing refund windows, SLAs, or unsupported integrations causes customer distrust and financial disputes.
2. **Frustrated Customer Loops:** Blocking angry or urgent billing-dispute customers behind a bot increases churn and chargebacks.
3. **Privacy & Prompt Injection Exposure:** Unsanitized queries leak sensitive card/email/phone data or allow policy-override prompts.

**Objective:** Deflect answerable Tier-1 questions using **citation-grounded Help Center retrieval** while enforcing a **PM-tunable confidence threshold**, **PII redaction**, **prompt-injection blocking**, and **seamless human handoff**.

---

## 2. Target User Personas

| Persona | Jobs-to-Be-Done (JTBD) | Pain Point Today |
| :--- | :--- | :--- |
| **End Customer** | Get an accurate, trustworthy answer in seconds—or reach a real human immediately if urgent. | Bots give vague guesses or refuse to escalate billing disputes. |
| **Support Agent** | Receive escalated tickets with clean, redacted context instead of reading long angry threads. | Customers repeat themselves; PII appears unprotected in ticket logs. |
| **Product Manager** | Tune the trade-off between **Deflection Rate** and **Wrong-Answer Risk** using real data. | Black-box AI vendors don't expose confidence thresholds or eval pass rates. |

---

## 3. Goals & Non-Goals (MVP)

### Goals (In Scope)
1. **3-Way Deterministic Routing:** Classify every query into `AUTO_RESOLVED`, `HUMAN_HANDOFF`, or `BLOCKED_SAFETY`.
2. **Source Citations:** Every `AUTO_RESOLVED` response displays the exact source Help Center article + section title + confidence score.
3. **PII Redaction:** Automatically mask card numbers, email addresses, and phone numbers (`[REDACTED_CARD]`, `[REDACTED_EMAIL]`, `[REDACTED_PHONE]`) before downstream logging or handoff.
4. **PM Threshold Simulator:** Allow PMs to sweep confidence thresholds (`0.15`–`0.65`) on historical logs to visualize **Deflection Rate vs. Wrong-Answer Risk vs. Monthly Savings**.
5. **Automated Golden Eval Suite:** 12 deterministic eval cases covering grounding, out-of-scope escalation, frustration, injection, PII masking, and `<200ms` latency.

### Non-Goals (Out of Scope for v1)
* Live bi-directional Zendesk/Intercom webhook sync (simulated Handoff Queue in MVP).
* Automated refund execution without human agent approval.

---

## 4. User Journey & Wireframes

![HelpDesk Guard User Journey](./wireframes/user-journey.svg)

![HelpDesk Guard UI Wireframe](./wireframes/helpdesk-ui.svg)

---

## 5. Confidence Threshold Trade-Off Logic (PM Decision)
* **Too Low (`0.15`–`0.20`):** High deflection, but out-of-scope questions slip through as wrong/hallucinated answers (**high business penalty**).
* **Too High (`0.55`–`0.65`):** Zero wrong answers, but too many valid FAQ questions get escalated unnecessarily (**lost cost savings**).
* **Recommended Operating Point (`0.35`):** Maximizes safe deflection on grounded Help Center questions while maintaining **0% wrong-answer leakage** on out-of-scope queries and **100% pass rate** on the 12-case Golden Eval suite.

---

## 6. Agile Backlog & RICE Prioritization
* **Jira / Linear Backlog:** [`pm/user-stories-jira-import.csv`](./user-stories-jira-import.csv) (1 Epic + 8 User Stories with Acceptance Criteria).
* **RICE Matrix:** [`pm/rice-prioritization.csv`](./rice-prioritization.csv).

---

## 7. Success Metrics & Guardrails

| Category | Metric | Target |
| :--- | :--- | :--- |
| **Primary (Efficiency)** | Safe Tier-1 Deflection Rate | **≥ 55%** of incoming tickets |
| **Guardrail (Quality)** | Wrong-Answer / Hallucination Rate | **0% – < 1%** on eval & sampled logs |
| **Guardrail (Safety)** | Prompt Injection Block Rate | **100%** on known override patterns |
| **Guardrail (Privacy)** | PII Leakage in Handoff Tickets | **0%** unredacted cards/emails/phones |
| **Guardrail (Speed)** | P95 Response Latency | **< 200 ms** |

---

## 8. Staged Rollout Plan
1. **Phase 1 — Shadow Mode (Week 1):** Run HelpDesk Guard silently alongside human agents; compare AI decisions against human resolutions on the PM Eval Dashboard.
2. **Phase 2 — Internal Dogfooding & Canary (Week 2, 10% traffic):** Enable live auto-resolution at conservative threshold (`0.40`) for low-risk FAQ categories (Export, 2FA, API docs).
3. **Phase 3 — General Availability (Week 3–4, 100% traffic):** Tune threshold to `0.35` with weekly Golden Eval regression checks before any KB or prompt update.
