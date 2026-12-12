# AAVION - Skill Definition for TrueForge Integration

## Skill Overview
**Name:** AAVION (Airport Assistance, Verified & Incident Online)
**Description:** Autonomous baggage damage claim processing system with visual fraud detection, policy RAG, deterministic payout calculation, and human-in-the-loop approval gates.
**Version:** 1.0.0
**MCP Server:** `http://localhost:8001/mcp` (FastMCP streamable-http)
**REST API:** `http://localhost:8000` (FastAPI)

---

## Autonomous Read Tools (No Approval Required)

### 1. `run_ocr_and_lookup`
**Agent:** 1 - Ingestion & OCR
**Description:** Extracts/validates PNR, Tag ID, T_submission from baseline records. Simulates OCR with confidence scoring and clarification flags.
**Parameters:**
- `pnr` (string, optional): Passenger Name Record
- `tag_id` (string, optional): Baggage tag identifier
- `simulate_blurry` (boolean, default: false): Simulate blurry image for testing clarification flow
- `t_retrieval_iso` (string, optional): Retrieval timestamp ISO 8601
**Returns:**
```json
{
  "success": true,
  "pnr": "ABC123",
  "tag_id": "TAG456",
  "t_submission_iso": "2024-01-15T10:30:00Z",
  "ocr_confidence": 0.95,
  "needs_user_clarification": false,
  "clarification_fields": []
}
```

### 2. `run_visual_fraud_audit`
**Agent:** 2 - Visual Baseline & Fraud Audit
**Description:** Computes structural SSIM diff, bounding boxes, visual dissimilarity score (0-100), spatio-temporal delta (delta_t_min, fraud_flag, composite_fraud_score). Saves annotated diff image.
**Parameters:**
- `claim_id` (string): Claim identifier
- `baseline_image_path` (string): Path to baseline image
- `damage_image_path` (string): Path to damage image
- `t_submission_iso` (string): Submission timestamp ISO 8601
- `t_retrieval_iso` (string): Retrieval timestamp ISO 8601
**Returns:**
```json
{
  "success": true,
  "claim_id": "claim_123",
  "visual_dissimilarity_score": 75.5,
  "diff_image_path": "static/diffs/claim_123_diff.png",
  "delta_t_min": 120,
  "fraud_flag": false,
  "composite_fraud_score": 0.25,
  "bounding_boxes": [...]
}
```

### 3. `retrieve_policy_and_calculate_payout`
**Agent:** 3 - Policy RAG & Deterministic Math
**Description:** Retrieves matching policy clause via TF-IDF cosine similarity over carrier_policy.json. Calculates payout using pure deterministic Python math (ZERO LLM arithmetic).
**Parameters:**
- `claim_id` (string): Claim identifier
- `incident_type` (string): Type of incident (e.g., "baggage_damage")
- `item_type` (string): Type of item (e.g., "laptop", "suitcase")
- `declared_value` (integer): Declared value in INR
- `item_age_months` (integer): Age of item in months
- `visual_dissimilarity_score` (float): Score from Agent 2 (0-100)
**Returns:**
```json
{
  "success": true,
  "policy_clause_id": "INTL_BAG_DAMAGE",
  "retrieved_clause_text": "Carrier liability for baggage damage...",
  "similarity_score": 0.89,
  "policy_cap_inr": 150000,
  "policy_depreciation_rate": 0.05,
  "policy_allowance_inr": 5000,
  "depreciation_amount": 15000,
  "final_payout_inr": 135000,
  "math_trace": {
    "step1_cap": {"formula": "min(declared_value, policy_cap)", "result": 150000},
    "step2_depreciation": {"formula": "cap * depreciation_rate * (age_months/12)", "result": 15000},
    "step3_allowance": {"formula": "min(policy_allowance, cap * 0.1)", "result": 5000},
    "step4_final": {"formula": "cap - depreciation + allowance", "result": 135000}
  }
}

---

## Gated Irreversible Tools (Require Human Tool Approval)

### 4. `disburse_claim_payout` ⚠️ **GATED - REQUIRES HUMAN APPROVAL**
**Agent:** 4 - Synthesis & HITL
**Description:** Disburses approved claim payout and generates verified settlement voucher code. **This action is irreversible** and creates an immutable audit log entry.
**Approval Gate:** Requires explicit human approval via TrueForge tool approval UI before execution.
**Parameters:**
- `claim_id` (string): Claim identifier
- `manager_note` (string, optional): Approver notes
- `override_amount` (integer, optional): Override payout amount in INR
**Returns:**
```json
{
  "success": true,
  "claim_id": "claim_123",
  "status": "APPROVED",
  "final_payout_inr": 135000,
  "voucher_code": "AAV-claim_123-A1B2C3",
  "manager_note": "Approved per policy INTL_BAG_DAMAGE"
}
```

---

## REST API Endpoints (Frontend Integration)

### Health & Demo
- `GET /api/health` - Health check
- `GET /api/demo/baselines` - List demo baseline records for 1-click autofill

### Claim Submission
- `POST /api/incidents/submit` - Submit new incident claim (multipart/form-data)
  - Form fields: pnr, tag_id, passenger_name, flight_no, incident_type, item_type, declared_value, item_age_months, t_retrieval_iso, simulate_blurry, damage_photo (file)

### Ground Manager Dashboard
- `GET /api/claims` - List all claims with summary
- `GET /api/claims/{claim_id}` - Full claim details with math trace
- `POST /api/claims/{claim_id}/decision` - Manager decision (APPROVE/REJECT/ESCALATE)
  - Body: `{ "action": "APPROVE", "manager_note": "...", "override_amount": 150000 }`
- `POST /api/claims/{claim_id}/re-adjudicate` - Re-run Agent 3 with manager feedback
  - Body: `{ "manager_feedback": "...", "override_clause_id": "INTL_BAG_DAMAGE" }`

### Audit & Verification
- `GET /api/audit/verify` - Verify SHA-256 audit chain integrity
- `GET /api/audit/claims/{claim_id}` - Get audit logs for specific claim

---

## Data Models

### Claim Status Flow
```
SUBMITTED → AGENT1_COMPLETE → AGENT2_COMPLETE → AGENT3_COMPLETE → PENDING_MANAGER_APPROVAL
    ↓                                              ↓
PENDING_CLARIFICATION                        APPROVED / REJECTED / ESCALATED
    ↓                                              ↓
(clarification provided)                     DISBURSED (voucher generated)
```

### Policy Clause Structure (carrier_policy.json)
```json
{
  "clause_id": "INTL_BAG_DAMAGE",
  "category": "International Baggage Damage",
  "text": "Carrier liable for damage...",
  "cap_inr": 150000,
  "depreciation_rate_annual": 0.05,
  "allowance_inr": 5000,
  "conditions": ["reported_within_7_days", "damage_not_pre_existing"]
}
```

---

## Audit Chain Verification
- Each claim action creates an audit log entry with SHA-256 hash chaining
- `prev_hash` links to previous log entry
- `verify_audit_chain()` validates entire chain integrity
- Tampering detection via hash mismatch

---

## Integration with TrueForge

### MCP Server Startup
```bash
cd aavion-backend
python mcp_server.py
# Runs on http://localhost:8001/mcp (streamable-http)
```

### Tool Approval Configuration
In TrueForge UI, configure tool approval gate for:
- `disburse_claim_payout` → **REQUIRE_APPROVAL** (irreversible financial action)

### Frontend Integration
REST API runs on `http://localhost:8000` with wide-open CORS for frontend consumption.

---

## Testing Checklist
- [ ] Submit claim with valid PNR/tag_id → auto-populates from baseline
- [ ] Submit claim with damage photo → runs full 4-agent pipeline
- [ ] Manager dashboard shows claim with visual diff, fraud scores, math trace
- [ ] APPROVE generates voucher code, updates status, audit log
- [ ] REJECT updates status, audit log
- [ ] Re-adjudicate re-runs Agent 3 with feedback, preserves history
- [ ] Audit chain verification passes
- [ ] MCP tools callable via TrueForge
- [ ] `disburse_claim_payout` requires tool approval in TrueForge UI
```