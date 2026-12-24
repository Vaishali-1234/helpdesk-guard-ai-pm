# HelpDesk Guard — Grounded AI Support Deflection & Human-Handoff Platform

> **0-to-1 AI Product Management Project:** Built a working citation-grounded customer support assistant with PII & prompt-injection guardrails, confidence-gated human handoff, a PM threshold trade-off simulator, A/B rollout significance testing, and a 12-case automated AI Eval suite—paired with a live **Notion PRD, Figma wireframes, Jira/Linear Sprint Backlog, and RICE matrix**.

### Live Product Management Artifacts
* **Interactive Web Prototype (GitHub Pages):** [HelpDesk Guard — Live Interactive Demo](https://vaishali-1234.github.io/helpdesk-guard-ai-pm/)
* **Notion PM Portfolio & PRD:** [HelpDesk Guard — AI PM Portfolio](https://torch-shrimp-d67.notion.site/HelpDesk-Guard-AI-PM-Portfolio-43ff36e10f66805bb8d9e08003470c84) · [Executive PRD](https://torch-shrimp-d67.notion.site/PRD-723f36e10f66835c8a83816de76c4d0e)
* **Figma Wireframes & PM Flows:** [HelpDesk Guard — Wireframes & PM Flows](https://www.figma.com/design/3dXXeBcnr75pAsJMvwK63S/HelpDesk-Guard-%E2%80%94-Wireframes---PM-Flows?node-id=0-1&p=f&t=0CaiuHarzXlfPFRM-0)
* **PM Interview Walkthrough:** [pm/INTERVIEW-PREP.md](./pm/INTERVIEW-PREP.md)

---

## Why This Product Exists
AI customer support bots fail when they either **hallucinate confident-sounding wrong answers** (e.g., inventing refund policies) or **trap frustrated customers in endless bot loops**. **HelpDesk Guard** puts PM-controlled reliability guardrails in front of AI support:

1. **Citation-Grounded Retrieval:** Answers strictly from verified Help Center Markdown docs with source citations.
2. **Confidence-Gated Human Handoff:** Escalates low-confidence, out-of-scope, or frustrated billing queries into a structured `HandoffTicket` payload (`HD-xxxx`) instead of guessing.
3. **Safety & Privacy Guardrails:** Redacts PII (cards, emails, phones) before escalation and blocks prompt-injection / policy-override attempts.
4. **PM Threshold Trade-Off Simulator:** Lets PMs tune the confidence threshold live and compare **Deflection Rate % vs. Wrong-Answer Risk % vs. Monthly Cost Savings**.

---

## Product & Engineering Artifacts

| Pillar | What Was Built | File |
| :--- | :--- | :--- |
| **Core AI Routing Engine** | TF-IDF + coverage retriever, PII redactor, injection detector, 3-way router (`AUTO_RESOLVED` / `HUMAN_HANDOFF` / `BLOCKED_SAFETY`) | [engine.py](./src/helpdesk_guard/engine.py) |
| **PM Threshold Trade-Off Simulator** | Sweeps confidence thresholds (`0.15`–`0.65`) over labeled support logs (`data/support_logs.csv`) | [analytics.py](./src/helpdesk_guard/analytics.py) |
| **Automated AI Eval Suite** | 12-case Golden Eval harness (grounding, out-of-scope handoff, frustration, injection, PII masking, `<200ms` latency) | [evals.py](./src/helpdesk_guard/evals.py) |
| **A/B Experiment & CI Gate** | Two-proportion z-test rollout simulator (`SHIP` / `HOLD` / `ITERATE`) + GitHub Actions CI enforcing 100% eval pass rate | [ab_test.py](./src/helpdesk_guard/ab_test.py), [ci.yml](./.github/workflows/ci.yml) |
| **5-Tab Streamlit PM Console** | Live chat + agent hints, Plotly threshold curve, Golden Eval scorecard, Handoff Queue, and A/B + Telemetry stream | [app.py](./app.py) |
| **Product Requirements (Notion)** | Executive AI PRD: Business Case, RACI, Goals/Non-Goals, Architecture Flow, Gantt Milestones, Telemetry Plan | [pm/PRD.md](./pm/PRD.md) |
| **Prioritization (RICE)** | Quantitative feature scoring matrix across 5 capabilities | [pm/rice-prioritization.csv](./pm/rice-prioritization.csv) |
| **Agile Backlog (Jira / Linear)** | 1 Epic + 8 User Stories with Acceptance Criteria & Story Points | [pm/user-stories-jira-import.csv](./pm/user-stories-jira-import.csv) |
| **Design & Visuals (Figma)** | 4 Editable SVGs: User Journey, UI Wireframe, 4-Week Gantt Roadmap & Threshold Trade-Off Curve | [pm/wireframes/](./pm/wireframes/) |

---

## Quickstart (Run Locally)

```bash
pip install -r requirements.txt
pytest -v
streamlit run app.py
```

---

## Import PM Artifacts into Jira, Figma & Notion
* **Jira / Linear:** Import `pm/user-stories-jira-import.csv` via CSV Import to generate your Sprint 1 Kanban/Scrum board.
* **Figma:** Drag `pm/wireframes/user-journey.svg` and `pm/wireframes/helpdesk-ui.svg` onto a Figma canvas as editable vector layers.
* **Notion:** Use `Import → Markdown & CSV` on `pm/PRD.md` and `pm/rice-prioritization.csv`.
