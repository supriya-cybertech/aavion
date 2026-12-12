"""
SHA-256 Hash-Chained Audit Log for AAVION
Immutable audit trail with cryptographic verification.
"""
import json
import hashlib
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any


DB_PATH = "aavion.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def add_audit_log(claim_id: str, event_type: str, actor: str, payload: dict, prev_hash: str = None) -> str:
    """Add audit log entry with SHA-256 hash chaining."""
    conn = get_db_connection()
    cursor = conn.cursor()

    payload_json = json.dumps(payload, sort_keys=True)

    if prev_hash is None:
        cursor.execute("SELECT curr_hash FROM audit_logs WHERE claim_id = ? ORDER BY id DESC LIMIT 1", (claim_id,))
        row = cursor.fetchone()
        prev_hash = row["curr_hash"] if row else "0" * 64

    curr_hash = hashlib.sha256((prev_hash + payload_json).encode()).hexdigest()

    cursor.execute("""
        INSERT INTO audit_logs (claim_id, event_type, actor, payload_json, prev_hash, curr_hash)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (claim_id, event_type, actor, payload_json, prev_hash, curr_hash))

    conn.commit()
    conn.close()
    return curr_hash


def get_audit_logs(claim_id: str = None) -> List[Dict[str, Any]]:
    """Get audit logs, optionally filtered by claim_id."""
    conn = get_db_connection()
    cursor = conn.cursor()
    if claim_id:
        cursor.execute("SELECT * FROM audit_logs WHERE claim_id = ? ORDER BY id", (claim_id,))
    else:
        cursor.execute("SELECT * FROM audit_logs ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def verify_audit_chain() -> Dict[str, Any]:
    """Verify the entire SHA-256 audit chain integrity."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM audit_logs ORDER BY id")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return {"valid": True, "total_records": 0, "details": []}

    prev_hash = "0" * 64
    all_valid = True
    details = []

    for row in rows:
        payload_json = row["payload_json"]
        expected_hash = hashlib.sha256((prev_hash + payload_json).encode()).hexdigest()
        is_valid = (row["curr_hash"] == expected_hash and row["prev_hash"] == prev_hash)

        if not is_valid:
            all_valid = False

        details.append({
            "record_id": row["id"],
            "claim_id": row["claim_id"],
            "event_type": row["event_type"],
            "valid": is_valid,
            "expected_hash": expected_hash,
            "actual_hash": row["curr_hash"]
        })
        prev_hash = row["curr_hash"]

    return {
        "valid": all_valid,
        "total_records": len(rows),
        "details": details
    }