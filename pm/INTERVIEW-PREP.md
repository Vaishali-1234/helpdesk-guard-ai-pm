# PM Interview Walkthrough Guide — HelpDesk Guard

Use this cheat sheet to walk interviewers through **HelpDesk Guard** like an experienced Product Manager (without getting stuck on low-level code).

---

## 1. The 60-Second Pitch (*"Tell me about your best project"*)
> *"I built **HelpDesk Guard**, a 0-to-1 AI customer-support product designed to cut Tier-1 support costs without sacrificing trust. Normally, LLM support bots either hallucinate wrong refund/policy answers or trap frustrated users in loops.*
>
> *So I designed a 3-way guardrail router: first it masks PII (cards, emails, phones) and blocks prompt injections; then it checks retrieval confidence against a PM-tunable threshold. High-confidence questions auto-resolve with exact source citations, while low-confidence or angry billing disputes immediately create a prioritized `P0/P1` Human Handoff ticket with an agent hint.*
>
> *Using a threshold sweep across labeled logs, I found `0.35` was the sweet spot—delivering **60% safe deflection**, **0% wrong-answer leakage**, and **\$13,440/month** projected savings at 5,000 tickets/month, backed by a **12/12 Golden Eval gate**, a full **Notion PRD**, **Figma wireframes**, and an **A/B z-test rollout simulator**."*

---

## 2. How to Explain Your PM Decisions (4 Key Frameworks)

1. **Problem Discovery & User Empathy:**
   * **3 Personas:** *End Customer* (needs fast accurate answer or instant human help), *Support Agent* (needs clean redacted context, not raw PII), and *PM* (needs control over deflection vs. risk).
2. **Prioritization & Saying "No" (RICE):**
   * Ranked 5 features in RICE (`rice-prioritization.csv`). Shipped **Confidence-Gated Routing** (`9500`), **PII/Injection Guardrails** (`9500`), and **Frustration Handoff** (`3240`) in MVP. Deliberately deferred **Live Zendesk/Intercom Webhooks** (`800`) and **Autonomous Refunds** to v2 to validate safety first.
3. **Data-Driven Trade-Offs (Threshold `0.35`):**
   * At `0.15–0.20`, deflection was slightly higher (`65%`), but wrong-answer risk jumped to `5%`—cutting savings from `\$13,440` down to `\$11,560`.
   * At `0.65`, wrong answers stayed `0%`, but deflection collapsed to `30%` (`\$6,720` savings). `0.35` maximized net value with zero hallucinations.
4. **Launch Discipline & Evals:**
   * Defined a **3-Phase Rollout** (Shadow Mode → 10% Canary → 100% GA), **GitHub Actions CI Golden Eval Gate** (`12/12`), **5 Telemetry Events**, and a live **A/B two-proportion z-test** (`SHIP` only if statistically significant AND guardrails hold).

---

## 3. Tough Follow-Up Questions & Winning Answers

* **Q: Why didn’t you use OpenAI/GPT-4 directly instead of local TF-IDF?**
  * *A:* *"For an MVP guardrail & routing layer, I wanted deterministic, sub-200ms latency (`<10ms` in tests), zero API cost, and reproducible 12/12 Golden Evals. In production v2, the retriever sits right before an LLM synthesis step—and the exact same confidence gate, PII redactor, and eval harness still protect it."*
* **Q: What if an angry customer doesn’t use keywords like 'charged twice'?**
  * *A:* *"Great catch—regex patterns are only a fast v1 heuristic. For v2, I’d add an intent/sentiment classifier logged via `human_handoff_created` telemetry and track CSAT/re-open rates on `AUTO_RESOLVED` chats to catch missed frustration."*
* **Q: How does this relate to Frigga Cloud’s Code0?**
  * *A:* *"Both products solve the exact same core AI challenge: **trusting AI outputs on real multi-document context**. Just as HelpDesk Guard forces citations, blocks ungrounded answers below threshold `0.35`, and enforces human-in-the-loop checkpoints, Code0 uses repository context, write-isolation, and diff approvals so developers can trust AI workflows."*
