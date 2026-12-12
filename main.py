"""
AAVION FastAPI Backend Server
Port 8000 - REST API for Airport Assistance, Verified & Incident Online
"""
import os
import json
import uuid
from datetime import datetime
from typing import Optional
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

from utils.database import init_database
from utils.db import get_all_baselines, get_all_claims, get_claim, update_claim_status
from utils.audit import get_audit_logs, verify_audit_chain, add_audit_log
from agents.pipeline import run_full_pipeline

load_dotenv()

app = FastAPI(
    title="AAVION API",
    description="Airport Assistance, Verified & Incident Online - Autonomous Business Operations",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path("static")
STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.on_event("startup")
async def startup_event():
    init_database()
    print("AAVION Backend started on port 8000")


class DecisionRequest(BaseModel):
    action: str
    manager_note: Optional[str] = None
    override_amount: Optional[int] = None


class ReadjudicateRequest(BaseModel):
    manager_feedback: str
    override_clause_id: Optional[str] = None




@app.get("/api/demo/baselines")
async def get_demo_baselines():
    baselines = get_all_baselines()
    return {
        "baselines": [
            {
                "pnr": b["pnr"],
                "tag_id": b["tag_id"],
                "passenger_name": b["passenger_name"],
                "flight_no": b["flight_no"],
                "item_type": b["item_type"],
                "declared_value": b["declared_value"],
                "item_age_months": b["item_age_months"],
                "t_submission_iso": b["t_submission_iso"],
                "baseline_image_url": f"/static/baselines/{Path(b['baseline_image_path']).name}"
            }
            for b in baselines
        ]
    }


@app.post("/api/incidents/submit")
async def submit_incident(
    pnr: Optional[str] = Form(None),
    tag_id: Optional[str] = Form(None),
    passenger_name: Optional[str] = Form(None),
    flight_no: Optional[str] = Form(None),
    incident_type: str = Form("baggage_damage"),
    item_type: Optional[str] = Form(None),
    declared_value: Optional[int] = Form(None),
    item_age_months: Optional[int] = Form(None),
    t_retrieval_iso: Optional[str] = Form(None),
    simulate_blurry: bool = Form(False),
    damage_photo: Optional[UploadFile] = File(None)
):
    claim_input = {
        "pnr": pnr,
        "tag_id": tag_id,
        "passenger_name": passenger_name,
        "flight_no": flight_no,
        "incident_type": incident_type,
        "item_type": item_type,
        "declared_value": declared_value,
        "item_age_months": item_age_months,
        "t_retrieval_iso": t_retrieval_iso,
        "simulate_blurry": simulate_blurry
    }

    damage_image_path = None
    if damage_photo:
        upload_dir = STATIC_DIR / "uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{uuid.uuid4().hex}_{damage_photo.filename}"
        file_path = upload_dir / filename
        content = await damage_photo.read()
        with open(file_path, "wb") as f:
            f.write(content)
        damage_image_path = str(file_path)
        claim_input["damage_image_path"] = damage_image_path

    result = run_full_pipeline(claim_input)

    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])

    return result


@app.get("/api/claims")
async def list_claims():
    claims = get_all_claims()
    return {
        "claims": [
            {
                "claim_id": c["claim_id"],
                "pnr": c["pnr"],
                "tag_id": c["tag_id"],
                "passenger_name": c["passenger_name"],
                "flight_no": c["flight_no"],
                "incident_type": c["incident_type"],
                "status": c["status"],
                "final_payout_inr": c["final_payout_inr"],
                "fraud_flag": c["fraud_flag"],
                "composite_fraud_score": c["composite_fraud_score"],
                "created_at": c["created_at"]
            }
            for c in claims
        ]
    }


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "AAVION", "version": "1.0.0"}


@app.get("/api/claims/{claim_id}")
async def get_claim_details(claim_id: str):
    claim = get_claim(claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    math_trace = {}
    if claim.get("math_trace"):
        try:
            math_trace = json.loads(claim["math_trace"])
        except:
            pass

    return {
        "claim_id": claim["claim_id"],
        "pnr": claim["pnr"],
        "tag_id": claim["tag_id"],
        "passenger_name": claim["passenger_name"],
        "flight_no": claim["flight_no"],
        "incident_type": claim["incident_type"],
        "item_type": claim["item_type"],
        "declared_value": claim["declared_value"],
        "item_age_months": claim["item_age_months"],
        "t_submission_iso": claim["t_submission_iso"],
        "t_retrieval_iso": claim["t_retrieval_iso"],
        "damage_image_path": claim["damage_image_path"],
        "baseline_image_path": claim["baseline_image_path"],
        "diff_image_path": claim["diff_image_path"],
        "diff_image_url": f"/static/diffs/{claim_id}_diff.png" if claim["diff_image_path"] else None,
        "ocr_confidence": claim["ocr_confidence"],
        "needs_user_clarification": claim["needs_user_clarification"],
        "visual_dissimilarity_score": claim["visual_dissimilarity_score"],
        "delta_t_min": claim["delta_t_min"],
        "fraud_flag": claim["fraud_flag"],
        "composite_fraud_score": claim["composite_fraud_score"],
        "policy_clause_id": claim["policy_clause_id"],
        "policy_cap_inr": claim["policy_cap_inr"],
        "policy_depreciation_rate": claim["policy_depreciation_rate"],
        "policy_allowance_inr": claim["policy_allowance_inr"],
        "depreciation_amount": claim["depreciation_amount"],
        "final_payout_inr": claim["final_payout_inr"],
        "math_trace": math_trace,
        "status": claim["status"],
        "manager_note": claim["manager_note"],
        "override_amount": claim["override_amount"],
        "created_at": claim["created_at"],
        "updated_at": claim["updated_at"]
    }


@app.post("/api/claims/{claim_id}/decision")
async def manager_decision(claim_id: str, decision: DecisionRequest):
    claim = get_claim(claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    if claim["status"] != "PENDING_MANAGER_APPROVAL":
        raise HTTPException(status_code=400, detail=f"Claim already {claim['status']}")

    action = decision.action.upper()
    if action not in ["APPROVE", "REJECT", "ESCALATE"]:
        raise HTTPException(status_code=400, detail="Invalid action. Must be APPROVE, REJECT, or ESCALATE")

    if action == "APPROVE":
        final_status = "APPROVED"
        final_payout = decision.override_amount if decision.override_amount is not None else claim["final_payout_inr"]
        voucher_code = f"AAV-{claim_id}-{uuid.uuid4().hex[:6].upper()}"
    elif action == "REJECT":
        final_status = "REJECTED"
        final_payout = 0
        voucher_code = None
    else:
        final_status = "ESCALATED"
        final_payout = 0
        voucher_code = None

    update_claim_status(claim_id, final_status, decision.manager_note, decision.override_amount)

    add_audit_log(claim_id, f"CLAIM_{action}", "MANAGER", {
        "action": action,
        "manager_note": decision.manager_note,
        "override_amount": decision.override_amount,
        "final_payout": final_payout,
        "voucher_code": voucher_code
    })

    return {
        "success": True,
        "claim_id": claim_id,
        "status": final_status,
        "final_payout_inr": final_payout,
        "voucher_code": voucher_code,
        "manager_note": decision.manager_note
    }


@app.post("/api/claims/{claim_id}/re-adjudicate")
async def readjudicate_claim(claim_id: str, request: ReadjudicateRequest):
    claim = get_claim(claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    from agents.pipeline import run_agent3_policy_rag_math, update_claim_policy, POLICY_CLAUSES, calculate_payout_deterministic

    agent1_data = {
        "item_type": claim["item_type"],
        "declared_value": claim["declared_value"],
        "item_age_months": claim["item_age_months"]
    }

    if request.override_clause_id:
        clause = next((c for c in POLICY_CLAUSES if c["clause_id"] == request.override_clause_id), None)
        if clause:
            payout_result = calculate_payout_deterministic(clause, claim["declared_value"], claim["item_age_months"])
            agent3_result = {
                "success": True,
                **payout_result,
                "retrieved_clause_text": clause["text"],
                "similarity_score": 1.0
            }
        else:
            raise HTTPException(status_code=400, detail="Override clause not found")
    else:
        agent3_result = run_agent3_policy_rag_math(agent1_data, claim["incident_type"], claim["visual_dissimilarity_score"])

    update_claim_policy(claim_id, agent3_result)
    update_claim_status(claim_id, "PENDING_MANAGER_APPROVAL")

    add_audit_log(claim_id, "RE_ADJUDICATED", "MANAGER", {
        "manager_feedback": request.manager_feedback,
        "override_clause_id": request.override_clause_id,
        "new_payout": agent3_result["final_payout_inr"],
        "new_clause": agent3_result["policy_clause_id"]
    })

    return {
        "success": True,
        "claim_id": claim_id,
        "status": "PENDING_MANAGER_APPROVAL",
        "new_recommended_payout_inr": agent3_result["final_payout_inr"],
        "policy_clause_id": agent3_result["policy_clause_id"],
        "math_trace": agent3_result["math_trace"]
    }


@app.get("/api/audit/verify")
async def verify_audit():
    verification = verify_audit_chain()
    logs = get_audit_logs()
    return {
        "verification": verification,
        "audit_logs": logs
    }


@app.get("/api/audit/claims/{claim_id}")
async def get_claim_audit(claim_id: str):
    logs = get_audit_logs(claim_id)
    return {"claim_id": claim_id, "audit_logs": logs}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)