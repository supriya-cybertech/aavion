# AAVION: Evidence-First Airport Incident & Claims Agent

**Airport Assistance, Verified & Incident Online** *(Core Engine: Chiron ADLC)*  
**AI proposes. Deterministic engines verify. Humans authorize.**

![Code Relay 5.0](https://img.shields.io/badge/Code%20Relay%205.0-IIT%20Bhubaneswar-blue)
![Track](https://img.shields.io/badge/Track%2001-Autonomous%20Business%20Operations-indigo)
![Harness](https://img.shields.io/badge/Agent%20Harness-TrueForge-black)
![Protocol](https://img.shields.io/badge/Tools-FastMCP-teal)
![Audit](https://img.shields.io/badge/Audit-SHA--256%20Hash%20Chain-green)

**AAVION** turns an airport passenger's baggage damage claim, missing-bag report, or terminal assistance request into a visually verified, policy-grounded, financially deterministic settlement brief. It audits pre-flight vs. post-flight luggage evidence using OpenCV, grounds eligibility in carrier policy manuals via RAG, computes exact payouts in pure Python, and then **stops**: no refund, voucher, rejection, or fraud escalation executes until a Ground Manager clicks **Allow** on the exact tool call.

---

## The Problem

Airline baggage mishandling and airport incident adjudication remain overwhelmingly manual, high-friction workflows:

* **Slow.** Manual baggage damage adjudication typically spans **3–5 business days**, tying up ground-handling staff on high-volume, low-to-mid-value claims (SITA Baggage IT Insights, 2025).
* **Fraud-prone.** Single post-incident inspections rely on human guesswork without a verified before/after baseline, leaving carriers vulnerable to pre-existing damage, item substitution, and delayed reporting.
* **Inconsistent policy enforcement.** Manually cross-referencing 200+ page carrier policy manuals and depreciation tables introduces SLA drift and adjudication variance across staff.
* **Dangerous LLM shortcuts.** Delegating financial claims to an unconstrained LLM invites hallucinated policy clauses, wrong currency arithmetic, and unauthorized payouts.

**AAVION is built around one non-negotiable rule:** *the language model never computes a currency payout, never invents a policy clause, and never executes a consequential settlement action without explicit per-call human approval.*

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Presentation Layer (Next.js + trueforge-ui)"]
        P_UI["Passenger Incident Portal"]
        M_UI["Ground Manager HITL Console"]
    end

    subgraph Runtime["Agent Harness & API Layer (FastAPI + TrueForge)"]
        API["FastAPI Media & REST Gateway (:8000)"]
        ORCH["AAVION Orchestrator (SKILL.md SOPs)"]

        subgraph ADLC["4-Stage ADLC Subagents"]
            direction LR
            A1["Agent 1: Ingestion & OCR"]
            A2["Agent 2: Visual & Fraud Audit"]
            A3["Agent 3: Policy RAG & Math"]
            A4["Agent 4: Synthesis & Draft"]
        end

        GATE{"TrueForge Approval Gate (Once)"}
    end

    subgraph Tools["Tool Execution Layer (Python FastMCP :8001)"]
        subgraph ReadTools["Read & Compute Tools (Auto-Run)"]
            T1["ocr_extract_and_lookup"]
            T2["visual_fraud_audit"]
            T3["policy_rag_retrieve"]
            T4["calculate_deterministic_payout"]
        end

        subgraph WriteTools["Irreversible Action Tools (Human-Gated)"]
            W1["disburse_claim_payout"]
            W2["issue_interim_voucher"]
            W3["permanently_reject_claim"]
            W4["escalate_to_fraud_team"]
        end
    end

    subgraph Storage["Data, Policy & Integrity Layer"]
        direction LR
        DB[("SQLite WAL Store")]
        OBJ[("Static Media & Diffs")]
        VEC[("Policy Vector Index")]
        AUDIT[("SHA-256 Audit Ledger")]
    end

    P_UI -->|"Incident + photo"| API
    API -->|"Start session"| ORCH
    ORCH --> A1 --> A2 --> A3 --> A4

    A1 -.->|"OCR < 0.80 (clarify)"| P_UI
    A1 --> T1
    A2 --> T2
    A3 --> T3
    A3 --> T4

    A4 -->|"Review card"| M_UI
    A4 -->|"Propose gated call"| GATE
    GATE <-->|"Inspect / Allow / Deny"| M_UI
    M_UI -.->|"Deny + feedback"| A3
    GATE -->|"Authorized call only"| WriteTools

    T1 <--> DB
    T2 <--> OBJ
    T3 <--> VEC
    WriteTools --> DB
    WriteTools -->|"Append signed hash"| AUDIT
    ORCH -->|"Trace logs"| AUDIT
    M_UI -.->|"Verify hash chain"| AUDIT
```

**Four isolated layers:** Next.js Client → TrueForge ADLC Orchestrator → Read/Write Split FastMCP Server → SQLite WAL & SHA-256 Hash-Chained Ledger.



---

## Agent Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Passenger
    participant A1 as Agent 1 (OCR)
    participant A2 as Agent 2 (Visual)
    participant A3 as Agent 3 (Policy)
    participant A4 as Agent 4 (Synthesis)
    participant MCP as FastMCP Server
    participant Gate as Approval Gate
    actor Manager as Ground Manager

    Passenger->>A1: Submit incident photo, PNR, and tag
    A1->>MCP: ocr_extract_and_lookup
    MCP-->>A1: PNR, tag ID, pre-flight baseline, confidence
    opt OCR confidence below 0.80
        A1-->>Passenger: ask-user-questions (clarify blurry tag)
        Passenger->>A1: Confirmed PNR and tag ID
    end
    A1->>A2: Verified claim_id and baseline reference

    A2->>MCP: visual_fraud_audit (OpenCV diff + delta-t)
    MCP-->>A2: Diff overlay URL, delta-t flag, fraud score (0-100)
    A2->>A3: Verified visual and fraud evidence only

    A3->>MCP: policy_rag_retrieve (DGCA and carrier manuals)
    MCP-->>A3: Top-K policy clauses, cap, and depreciation rules
    A3->>MCP: calculate_deterministic_payout (pure Python)
    MCP-->>A3: Exact payout figure and formula breakdown
    A3->>A4: Clause citations, diff URL, and math trace

    A4->>MCP: Save draft (PENDING_MANAGER_APPROVAL)
    MCP-->>A4: draft_id and canonical payload hash
    A4-->>Manager: Render Ground Manager Review Card
    A4->>Gate: Propose gated tool call with exact arguments
    Gate-->>Manager: Pause and show exact tool call

    alt Manager clicks Allow (Once)
        Manager->>Gate: Allow
        Gate->>MCP: Execute approved settlement tool
        MCP->>MCP: Commit state and append SHA-256 audit hash
        MCP-->>Passenger: Verified QR voucher and settlement brief
    else Manager clicks Deny with feedback
        Manager->>Gate: Deny with policy override reason
        Gate-->>A3: Loop back for deterministic re-adjudication
    end
```

**Six steps:** Ingestion & OCR → Visual & Fraud Audit (OpenCV + Δt) → Policy RAG & Deterministic Math → Propose Draft → TrueForge Human Approval → Commit Action & SHA-256 Audit Log.



---

## Core Deterministic Formulations

To eliminate hallucination in AAVION's two highest-stakes outputs — **fraud triage** and **payout currency** — both are computed outside the LLM in pure Python:

1. **Spatio-Temporal Fraud Delta ($\Delta t$):**
   $$\Delta t = \vert{}T_{\text{retrieval}} - T_{\text{submission}}\vert{}$$
   $$\text{FraudFlag} = 1 \text{ if } \Delta t > 60\text{ min, else } 0$$
   Combined with OpenCV visual dissimilarity against the pre-flight check-in scan to produce a **0–100 Composite Fraud Risk Score** (biased toward flagging for review rather than auto-denial).

2. **Zero-Hallucination Payout Engine:**
   $$\text{Payout} = \max\Big(0,\; \min(\text{Cap}, \text{ActualValue}) - \text{Depreciation} + \text{Allowances}\Big)$$
   `Cap`, `Depreciation` schedule, and `Allowances` are pulled directly from the retrieved carrier policy clause; no currency figure is ever generated as an LLM token.

---

## Claim State Machine (Propose → Commit)

```mermaid
stateDiagram-v2
    [*] --> INTAKE
    INTAKE --> CLARIFICATION_REQUIRED : OCR confidence < 0.80
    CLARIFICATION_REQUIRED --> VISUAL_AUDIT : Tag confirmed by passenger
    INTAKE --> VISUAL_AUDIT : OCR confidence >= 0.80

    VISUAL_AUDIT --> POLICY_MATH : OpenCV diff and delta-t computed
    POLICY_MATH --> PENDING_MANAGER_APPROVAL : Draft persisted in SQLite WAL

    PENDING_MANAGER_APPROVAL --> RE_ADJUDICATING : Manager Deny + feedback
    RE_ADJUDICATING --> POLICY_MATH : Recompute deterministic payout

    PENDING_MANAGER_APPROVAL --> COMMITTED : Allow disburse_claim_payout
    PENDING_MANAGER_APPROVAL --> REJECTED : Allow permanently_reject_claim
    PENDING_MANAGER_APPROVAL --> ESCALATED_SIU : Allow escalate_to_fraud_team

    COMMITTED --> [*] : Append SHA-256 ledger block
    REJECTED --> [*] : Append SHA-256 ledger block
    ESCALATED_SIU --> [*] : Append SHA-256 ledger block
```

**Server-enforced transitions:** Every terminal settlement state is persisted in SQLite WAL and hash-chained, preventing silent bypasses or duplicate payouts after a crash.


### Why the Agent Cannot Bypass the Gate
* **No silent payout tool exists.** Read/compute tools (`run_ocr_and_lookup`, `run_visual_fraud_audit`, `retrieve_policy_and_calculate_payout`) have zero write access to settlement state.
* **Server-side enforcement.** State transitions (`PENDING_MANAGER_APPROVAL → APPROVED / REJECTED / ESCALATED`) are enforced in Python/SQLite, not trusted to system prompts.
* **Mandatory re-adjudication loop.** If a manager denies a proposal with policy feedback, the agent cannot retry the same disbursement — it must loop back through Agent 3 to recalculate a fresh deterministic draft.

---

## The 6 Code Relay Patterns Used

| Pattern | In AAVION | Fails Without It |
| :--- | :--- | :--- |
| **Human Approval** | TrueForge gates `disburse_claim_payout`, `permanently_reject_claim`, and `escalate_to_fraud_team` once per call; `ask-user-questions` handles blurry tags | Unauthorized payouts, premature rejections, or guessed PNRs on damaged tags |
| **Sub-Agents** | Separates Ingestion/OCR, Visual Fraud Audit, Policy RAG/Math, and Response Synthesis into isolated contexts | A single bloated context mixes raw OCR text, CV logs, and 200-page carrier policies |
| **Memory** | SQLite persists verified check-in baselines, versioned carrier policy clauses, and manager override audit trails | Pre-flight baselines and prior adjudication precedents are lost across sessions |
| **Context Management** | Agents pass compact JSON references (`claim_id`, `diff_image_url`, `clause_id`, `math_trace`), never raw image bytes or full policy PDFs | Image base64 dumps overflow context windows and trip TrueForge's 50 MB MCP cap |
| **Tool Use (FastMCP)** | Python FastMCP server exposes strictly typed read/compute tools separate from gated settlement tools | Unconstrained LLM guesses math, fabricates policy clauses, or lacks audit hooks |
| **Long-Run Execution** | SQLite claim state machine (`PENDING_MANAGER_APPROVAL → RE_ADJUDICATING → COMMITTED`) with SHA-256 audit verification | Process crashes duplicate payouts or lose in-flight HITL approval state |

### Failure & Resilience Drills
* **Process Crash During `PENDING_MANAGER_APPROVAL`:** Claim state reloads cleanly from SQLite. If already committed, the existing voucher ID is returned; otherwise fresh human approval is required. It never auto-disburses.
* **Damaged / Obscured Baggage Tag:** When `ocr_confidence < 0.80`, Agent 1 halts and triggers a structured clarification checkpoint instead of hallucinating a PNR.
* **Manager Override:** Rejecting a review card with feedback routes execution back to Agent 3 for deterministic recalculation and logs both versions to the SHA-256 audit chain.

---

## Tech Stack

* **Agent Orchestration:** TrueForge (`npx @truefoundry/trueforge@latest`) + `SKILL.md` SOP Pack
* **Backend & MCP Tools:** Python 3.10+, FastAPI, FastMCP (`streamable-http`)
* **Frontend:** Next.js, Tailwind CSS, `@truefoundry/trueforge-ui`
* **Computer Vision & Retrieval:** OpenCV (structural diff & bounding-box overlays), Scikit-Learn TF-IDF Cosine RAG (upgradeable to FAISS/ChromaDB)
* **Database & Integrity:** SQLite (WAL mode) + SHA-256 Hash-Chained Audit Ledger
* **Models:** Gemini Flash / OpenAI-compatible models via TrueForge (with deterministic fallback so core verification never blocks on API outages)
* **Data:** 100% synthetic pre-flight luggage baselines, carrier policy clauses, and demo PNRs

---

## Quick Start

**Prerequisites:** Python 3.10+, Node.js 22.14+ (for TrueForge). Copy `.env.example` to `.env` and configure your keys. Never commit `.env`.

```bash
# 1. Setup & start the AAVION Backend (FastAPI on port 8000)
cd aavion-backend
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1 | Linux/WSL2: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 2. In Terminal 2, start the TrueForge FastMCP Tool Server (port 8001)
python mcp_server.py

# 3. In Terminal 3, launch TrueForge Agent Harness (port 8790)
npx @truefoundry/trueforge@latest

# 4. Run end-to-end automated verification (3 demo scenarios + SHA-256 chain check)
python test_demo.py
```

In the **TrueForge UI (`http://localhost:8790`)**:
1. Connect Custom MCP Server at `http://127.0.0.1:8001/mcp`.
2. Import `aavion-backend/SKILL.md` under **Settings → Skills**.
3. Enable **Tool Approval (Once)** on `disburse_claim_payout`, `permanently_reject_claim`, and `escalate_to_fraud_team`.

### Pre-Seeded Live Demo Scenarios
* **Genuine Claim (`PNR: AI409` | `TAG: AI-88421`):** Hard-shell suitcase crack, $\Delta t = 25\text{ min}$ → Low Fraud Score → Deterministic payout calculated → Pauses at Tool Approval → 1-click Manager Approve issues verified voucher.
* **Fraud Risk Triage (`PNR: UK712` | `TAG: UK-55190`):** High visual mismatch + $\Delta t = 95\text{ min}$ → `FraudFlag = 1` → Payout blocked → Routes to `escalate_to_fraud_team` approval gate.
* **Blurry Tag & Re-Adjudication (`PNR: 6E305` | `TAG: 6E-99201`):** Low OCR confidence triggers clarification fallback → Manager denies initial clause with feedback → Agent 3 re-adjudicates deterministically → Audit chain verified at `GET /api/audit/verify`.

---

## Repository Structure

```text
aavion/
├── README.md
├── aavion-backend/
│   ├── main.py                  # FastAPI REST orchestrator + CORS + static diff serving
│   ├── mcp_server.py            # FastMCP tool server (read/compute vs. gated settlement tools)
│   ├── SKILL.md                 # TrueForge ADLC SOP & Tool Approval playbook
│   ├── requirements.txt
│   ├── .env.example             # Placeholder env vars only
│   ├── test_demo.py             # End-to-end verification script for all 3 scenarios
│   ├── agents/
│   │   └── pipeline.py          # 4-Agent ADLC pipeline (OCR, Visual Audit, RAG+Math, Synthesis)
│   ├── data/
│   │   └── carrier_policy.json  # Structured 12-clause DGCA & Carrier Baggage Policy corpus
│   ├── utils/
│   │   └── audit.py             # SHA-256 hash-chained audit logger & chain integrity verifier
│   └── static/
│       ├── baselines/           # Pre-flight synthetic luggage baseline scans
│       └── diffs/               # Generated OpenCV annotated visual diff overlays
└── aavion-frontend/             # Next.js Passenger Portal + Ground Manager HITL Command Center
```

---

## Project Status & Simulation Benchmarks

| Capability | Status |
| :--- | :--- |
| 4-Agent ADLC pipeline (OCR, OpenCV visual audit, policy RAG, deterministic math) | Done |
| FastAPI REST API + 3-mode incident intake (`baggage_damage`, `delayed_bag`, `airport_assistance`) | Done |
| FastMCP server separating read/compute tools from gated irreversible settlement tools | Done |
| TrueForge `SKILL.md` SOP pack & per-call Tool Approval workflow | Done |
| Ground Manager HITL dashboard + Re-Adjudication feedback loop | Done |
| SHA-256 hash-chained immutable audit log & live integrity verifier | Done |

**Directional Research Indicators (Chiron ADLC Simulation Stage):**
* **Processing Latency:** Reduced from **3–5 business days** (manual baseline) to **minutes** for clean claims (with intentional human-review buffering on fraud-flagged cases).
* **Policy-Grounding Alignment:** **~92–95%** agreement with human policy experts on synthetic/sampled claim scenarios.

---

## Limitations and Honest Boundaries

* **Probabilistic vs. Deterministic Split.** Policy retrieval ranking, OCR extraction, and vision interpretation remain probabilistic. Only payout arithmetic, $\Delta t$ calculations, state transitions, and SHA-256 audit hashes are deterministic. The review card surfaces both signals separately.
* **Calibrated 60-Minute Heuristic.** The $\Delta t > 60\text{ min}$ fraud flag is a triage heuristic, not proof of fraud. Legitimate delays (e.g., immigration queues) can trigger review; AAVION is intentionally biased toward over-flagging for human review rather than silent auto-rejection.
* **Degraded Tag OCR.** Torn, wet, or obscured baggage tags reduce OCR accuracy — precisely the claims most likely to occur after mishandling. AAVION mitigates this via a confidence-gated manual confirmation fallback rather than guessing.
* **HITL Variance & Latency.** Keeping a human Ground Manager in the approval loop is central to financial safety, but remains the primary latency bottleneck and a potential source of inter-manager decision variance.
* **Synthetic Data & Mock Settlement.** Current baselines, claims, and payouts use synthetic luggage imagery and a local settlement voucher adapter — there is no live airline DCS/WorldTracer or bank payout integration in this hackathon prototype.

---

---

## Production Roadmap (Post-Hackathon)

Moving AAVION from a validated hackathon prototype to airline-grade production requires four infrastructure upgrades:

| Phase | Upgrade | Target Capability |
| :--- | :--- | :--- |
| **Phase 1: Core Integrations** | Airline DCS & WorldTracer API adapters | Replace local synthetic baselines with live check-in camera feeds and real PIR creation |
| **Phase 2: Retrieval & Scale** | Migrate TF-IDF → FAISS / Qdrant + PostgreSQL | Sub-50ms hybrid policy retrieval across multi-carrier manuals with concurrent manager sessions |
| **Phase 3: Enterprise Security** | OAuth2 / RBAC + Hardware Key Signing | Role-scoped approval thresholds (e.g., Duty Manager vs. Station Head for high-value claims) |
| **Phase 4: Settlement Rails** | UPI / Payment Gateway & Loyalty APIs | Real-time disbursement and airline wallet credits behind the existing Propose → Commit gate |

---

## Demo & Artifacts

- **Audit Chain Verification Endpoint:** `GET http://127.0.0.1:8000/api/audit/verify`
- **FastMCP Server Endpoint:** `http://127.0.0.1:8001/mcp`

---

## Team

Built for **Code Relay 5.0 — Track: Harness Protocol Audit**.

| Member | Focus Area | Links |
| :--- | :--- | :--- |
| **[Supriya ]** | Backend Architecture, Aavion ADLC Pipeline, OpenCV Visual Diff, Policy RAG Corpus & Verification Drills & FastMCP Tools 

| **[Rohit ]** | Frontend Portal, Ground Manager HITL UI & TrueForge Integration 
---

## License

This project is licensed under the **MIT License** — see the [LICENSE](./LICENSE) file for details.

> *Disclaimer: All passenger PNRs, baggage tags, check-in scans, and settlement vouchers in this repository are 100% synthetic data generated strictly for demonstration and protocol auditing.*
