"""
AAVION MCP Server for TrueForge Integration
Port 8001 - FastMCP streamable-http transport
Exposes autonomous read tools and gated irreversible tools.
"""
import os
import json
from typing import Dict, Any, Optional
from mcp.server.fastmcp import FastMCP

from agents.pipeline import (
    run_agent1_ingestion_ocr,
    run_agent2_visual_fraud_audit,
    run_agent3_policy_rag_math,
    run_agent4_synthesis_hitl,
    run_full_pipeline
)
from utils.db import get_claim, update_claim_status
from utils.audit import add_audit_log

# Initialize FastMCP server
mcp = FastMCP("AAVION", port=8001)


@mcp.tool()
def run_ocr_and_lookup(pnr: str = None, tag_id: str = None, simulate_blurry: bool = False, t_retrieval_iso: str = None) -> Dict[str, Any]:
    """
    Autonomous Read Tool: Agent 1 - Ingestion & OCR
    Extracts/validates PNR, Tag ID, T_submission, T_retrieval from baseline records.
    Returns ocr_confidence and needs_user_clarification flag.
    """
    claim_data = {
        "pnr": pnr,
        "tag_id": tag_id,
        "simulate_blurry": simulate_blurry,
        "t_retrieval_iso": t_retrieval_iso
    }
    return run_agent1_ingestion_ocr(claim_data)


@mcp.tool()
def run_visual_fraud_audit(claim_id: str, baseline_image_path: str, damage_image_path: str, t_submission_iso: str, t_retrieval_iso: str) -> Dict[str, Any]:
    """
    Autonomous Read Tool: Agent 2 - Visual Baseline & Fraud Audit
    Computes structural diff, bounding boxes, visual_dissimilarity_score (0-100),
    Spatio-Temporal Delta (delta_t_min, fraud_flag, composite_fraud_score).
    Saves annotated diff image to static/diffs/.
    """
    return run_agent2_visual_fraud_audit(claim_id, baseline_image_path, damage_image_path, t_submission_iso, t_retrieval_iso)


@mcp.tool()
def retrieve_policy_and_calculate_payout(claim_id: str, incident_type: str, item_type: str, declared_value: int, item_age_months: int, visual_dissimilarity_score: float) -> Dict[str, Any]:
    """
    Autonomous Read Tool: Agent 3 - Policy RAG & Deterministic Math
    Retrieves matching policy clause via TF-IDF cosine similarity over carrier_policy.json.
    Calculates payout using pure deterministic Python math (ZERO LLM arithmetic).
    Returns clause_id, cap, depreciation, allowances, final_payout, and full math_trace.
    """
    claim_data = {
        "item_type": item_type,
        "declared_value": declared_value,
        "item_age_months": item_age_months
    }
    return run_agent3_policy_rag_math(claim_data, incident_type, visual_dissimilarity_score)


@mcp.tool()
def disburse_claim_payout(claim_id: str, manager_note: str = "", override_amount: int = None) -> Dict[str, Any]:
    """
    GATED IRREVERSIBLE TOOL - REQUIRES HUMAN TOOL APPROVAL
    Disburses approved claim payout and generates verified settlement voucher code.
    This action is irreversible and creates an audit log entry.
    Only invoke after explicit human approval via TrueForge tool approval gate.
    """
    claim = get_claim(claim_id)
    if not claim:
        return {"success": False, "error": "Claim not found"}

    if claim["status"] != "PENDING_MANAGER_APPROVAL":
        return {"success": False, "error": f"Claim not in PENDING_MANAGER_APPROVAL (current: {claim['status']})"}

    final_payout = override_amount if override_amount is not None else claim["final_payout_inr"]
    voucher_code = f"AAV-{claim_id}-{os.urandom(3).hex().upper()}"

    update_claim_status(claim_id, "APPROVED", manager_note, override_amount)

    add_audit_log(claim_id, "CLAIM_APPROVED", "MCP_TOOL", {
        "action": "APPROVE",
        "manager_note": manager_note,
        "override_amount": override_amount,
        "final_payout": final_payout,
        "voucher_code": voucher_code,
        "invoked_by": "mcp_disburse_claim_payout"
    })

    return {
        "success": True,
        "claim_id": claim_id,
        "status": "APPROVED",
        "final_payout_inr": final_payout,
        "voucher_code": voucher_code,
        "manager_note": manager_note
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")