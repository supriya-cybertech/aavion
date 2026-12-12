"""
Database utility functions for AAVION.
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List


DB_PATH = "aavion.db"
STATIC_BASELINES_DIR = Path("static/baselines")
STATIC_DIFFS_DIR = Path("static/diffs")
STATIC_DIFFS_DIR.mkdir(parents=True, exist_ok=True)


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_baseline_by_pnr(pnr: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM baseline_records WHERE pnr = ?", (pnr,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_baseline_by_tag(tag_id: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM baseline_records WHERE tag_id = ?", (tag_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_baselines() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM baseline_records ORDER BY created_at")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def create_claim(claim_data: Dict[str, Any]) -> str:
    conn = get_db_connection()
    cursor = conn.cursor()
    claim_id = claim_data["claim_id"]
    cursor.execute("""
        INSERT INTO claims (claim_id, pnr, tag_id, passenger_name, flight_no, incident_type,
                           item_type, declared_value, item_age_months, t_submission_iso,
                           t_retrieval_iso, damage_image_path, baseline_image_path,
                           ocr_confidence, needs_user_clarification)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        claim_id, claim_data["pnr"], claim_data["tag_id"], claim_data["passenger_name"],
        claim_data["flight_no"], claim_data["incident_type"], claim_data["item_type"],
        claim_data["declared_value"], claim_data["item_age_months"],
        claim_data["t_submission_iso"], claim_data["t_retrieval_iso"],
        claim_data.get("damage_image_path"), claim_data["baseline_image_path"],
        claim_data.get("ocr_confidence", 1.0), claim_data.get("needs_user_clarification", False)
    ))
    conn.commit()
    conn.close()
    return claim_id


def update_claim_analysis(claim_id: str, analysis: Dict[str, Any]):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE claims SET
            diff_image_path = ?,
            visual_dissimilarity_score = ?,
            delta_t_min = ?,
            fraud_flag = ?,
            composite_fraud_score = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE claim_id = ?
    """, (
        analysis.get("diff_image_path"),
        analysis.get("visual_dissimilarity_score"),
        analysis.get("delta_t_min"),
        analysis.get("fraud_flag"),
        analysis.get("composite_fraud_score"),
        claim_id
    ))
    conn.commit()
    conn.close()


def update_claim_policy(claim_id: str, policy_result: Dict[str, Any]):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE claims SET
            policy_clause_id = ?,
            policy_cap_inr = ?,
            policy_depreciation_rate = ?,
            policy_allowance_inr = ?,
            depreciation_amount = ?,
            final_payout_inr = ?,
            math_trace = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE claim_id = ?
    """, (
        policy_result.get("policy_clause_id"),
        policy_result.get("policy_cap_inr"),
        policy_result.get("policy_depreciation_rate"),
        policy_result.get("policy_allowance_inr"),
        policy_result.get("depreciation_amount"),
        policy_result.get("final_payout_inr"),
        json.dumps(policy_result.get("math_trace", {})),
        claim_id
    ))
    conn.commit()
    conn.close()


def update_claim_status(claim_id: str, status: str, manager_note: str = None, override_amount: int = None):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE claims SET
            status = ?,
            manager_note = ?,
            override_amount = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE claim_id = ?
    """, (status, manager_note, override_amount, claim_id))
    conn.commit()
    conn.close()


def get_claim(claim_id: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM claims WHERE claim_id = ?", (claim_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_claims() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM claims ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]