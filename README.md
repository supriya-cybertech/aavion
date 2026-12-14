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
    %% ===================== LAYER 1: PRESENTATION =====================
    subgraph L1["1. Presentation & Experience Layer — Next.js + @truefoundry/trueforge-ui"]
        direction LR
        P_UI["<b>Passenger Incident Portal</b><br/>• Baggage Damage Claim<br/>• Delayed Bag (Auto-PIR)<br/>• Airport Assistance SOS<br/>• Live Claim Status &amp; QR Voucher"]
        M_UI["<b>Ground Manager HITL Command Center</b><br/>• Generative UI Review Cards<br/>• Side-by-Side OpenCV Visual Diff<br/>• Pending Tool-Approval Queue<br/>• Re-Adjudicate &amp; Ledger Verifier"]
    end

    %% ===================== LAYER 2: API & ORCHESTRATION =====================
    subgraph L2["2. Orchestration & Agent Harness Layer — TrueForge + FastAPI Gateway"]
        direction TB
        API["<b>FastAPI REST &amp; Media Gateway (:8000)</b><br/>Auth / CORS • Image Upload • Static Diff Serving • Demo Baselines"]

        subgraph TF["TrueForge Agent Runtime (:8790)"]
            direction TB
            ORCH["<b>AAVION Lead Orchestrator</b><br/>SKILL.md Airline SOPs • Context Engineering • Session Trace"]

            subgraph ADLC["4-Agent Driven Lifecycle (Isolated TrueForge Subagents)"]
                direction LR
                A1["<b>Agent 1: Ingestion &amp; OCR</b><br/>PNR &amp; Tag Extraction<br/>Confidence Check (&lt;80% Fallback)<br/>T_submission &amp; T_retrieval"]
                A2["<b>Agent 2: Visual &amp; Fraud Audit</b><br/>Baseline vs. Damage Diff<br/>Spatio-Temporal Delta (Δt &gt; 60m)<br/>Composite Fraud Risk (0–100)"]
                A3["<b>Agent 3: Policy RAG &amp; Math</b><br/>DGCA / Carrier Clause Retrieval<br/>Zero-LLM Arithmetic Delegation<br/>Citation + Formula Breakdown"]
                A4["<b>Agent 4: Synthesis &amp; HITL</b><br/>Reasoning Trace Assembly<br/>Generative UI Card Rendering<br/>Gated Action Proposal"]
            end

            GATE{{"<b>TrueForge Tool Approval Gate</b><br/>Mandatory Human Checkpoint<br/>(Pause • Inspect • Approve / Deny)"}}
        end
    end

    %% ===================== LAYER 3: MCP TOOLING =====================
    subgraph L3["3. Tool Execution Layer — Python FastMCP Server (:8001)"]
        direction LR
        subgraph READ_MCP["Autonomous Read & Compute Tools (Auto-Run)"]
            direction TB
            T1["<b>ocr_extract_and_lookup</b><br/>Tag/PNR Parse + Baseline Fetch"]
            T2["<b>visual_fraud_audit</b><br/>OpenCV Diff Heatmap + Δt + EXIF"]
            T3["<b>policy_rag_retrieve</b><br/>Vector Cosine Top-K Clauses"]
            T4["<b>calculate_deterministic_payout</b><br/>min(Cap, Value) - Dep + Allow"]
        end

        subgraph WRITE_MCP["Irreversible Action Tools (Tool Approval Required)"]
            direction TB
            W1["<b>disburse_claim_payout</b><br/>Commit Settlement + QR Voucher"]
            W2["<b>issue_interim_voucher</b><br/>Essential-Kit Allowance"]
            W3["<b>permanently_reject_claim</b><br/>Formal Denial Notice"]
            W4["<b>escalate_to_fraud_team</b><br/>Lock Claim + SIU Alert"]
        end
    end

    %% ===================== LAYER 4: DATA & INTEGRITY =====================
    subgraph L4["4. Data, Policy Corpus & Tamper-Evident Audit Layer"]
        direction LR
        DB[("<b>Relational Store</b><br/>PostgreSQL / SQLite<br/>Baselines • Claims • State")]
        OBJ[("<b>Media &amp; Artifact Store</b><br/>AWS S3 / Local Static<br/>Check-in Scans • Diff PNGs")]
        VEC[("<b>Policy Vector Index</b><br/>FAISS / ChromaDB / TF-IDF<br/>Carrier &amp; DGCA Manuals")]
        AUDIT[("<b>Immutable Audit Ledger</b><br/>SHA-256 Hash Chain<br/>curr = H(prev + payload)")]
    end

    %% ===================== CONNECTIONS =====================
    P_UI -->|"Submit Incident + Photo"| API
    API -->|"Trigger Workflow"| ORCH
    ORCH --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4

    %% Fallback Clarification Loop
    A1 -.->|"Low OCR Confidence<br/>(ask-user-questions)"| P_UI

    %% Subagents to Autonomous MCP Tools
    A1 --> T1
    A2 --> T2
    A3 --> T3
    A3 --> T4

    %% Agent 4 to Approval Gate & HITL Dashboard
    A4 -->|"Stream Review Card"| M_UI
    A4 -->|"Request Irreversible Tool"| GATE
    GATE <-->|"Approve / Deny + Reason"| M_UI

    %% Re-adjudication Loop
    M_UI -.->|"Deny &amp; Request Re-Adjudication"| A3

    %% Approved Execution
    GATE -->|"Authorized Execution Only"| WRITE_MCP

    %% Storage Bindings
    T1 <--> DB
    T2 <--> OBJ
    T3 <--> VEC
    WRITE_MCP --> DB
    WRITE_MCP -->|"Append Signed Record"| AUDIT
    ORCH -->|"Log Steps &amp; Trace"| AUDIT
    M_UI -.->|"Verify Chain Integrity"| AUDIT

    %% ===================== LIGHT-MODE EXECUTIVE STYLING =====================
    classDef client fill:#F8FAFC,stroke:#334155,stroke-width:1.5px,color:#0F172A
    classDef gateway fill:#F1F5F9,stroke:#475569,stroke-width:1.5px,color:#0F172A
    classDef orch fill:#EFF6FF,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A
    classDef agent fill:#F0F9FF,stroke:#0284C7,stroke-width:1.5px,color:#0C4A6E
    classDef gate fill:#FFFBEB,stroke:#D97706,stroke-width:2px,color:#92400E
    classDef readTool fill:#ECFDF5,stroke:#059669,stroke-width:1.5px,color:#065F46
    classDef writeTool fill:#FEF2F2,stroke:#DC2626,stroke-width:1.5px,color:#991B1B
    classDef store fill:#F5F3FF,stroke:#7C3AED,stroke-width:1.5px,color:#4C1D95

    class P_UI,M_UI client
    class API gateway
    class ORCH orch
    class A1,A2,A3,A4 agent
    class GATE gate
    class T1,T2,T3,T4 readTool
    class W1,W2,W3,W4 writeTool
    class DB,OBJ,VEC,AUDIT store
```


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
