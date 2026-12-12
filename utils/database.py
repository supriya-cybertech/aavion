"""
SQLite Database Setup & Seeding for AAVION
Auto-creates tables, seeds 3 demo PNR records, and generates synthetic baseline images.
"""
import sqlite3
import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import hashlib

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2


DB_PATH = "aavion.db"
STATIC_BASELINES_DIR = Path("static/baselines")
STATIC_BASELINES_DIR.mkdir(parents=True, exist_ok=True)


def get_db_connection():
    """Get a SQLite connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize database tables and seed demo data."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create baseline_records table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS baseline_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pnr TEXT NOT NULL UNIQUE,
            tag_id TEXT NOT NULL,
            passenger_name TEXT NOT NULL,
            flight_no TEXT NOT NULL,
            item_type TEXT NOT NULL,
            declared_value INTEGER NOT NULL,
            item_age_months INTEGER NOT NULL,
            t_submission_iso TEXT NOT NULL,
            baseline_image_path TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create claims table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            claim_id TEXT NOT NULL UNIQUE,
            pnr TEXT NOT NULL,
            tag_id TEXT NOT NULL,
            passenger_name TEXT NOT NULL,
            flight_no TEXT NOT NULL,
            incident_type TEXT NOT NULL,
            item_type TEXT NOT NULL,
            declared_value INTEGER NOT NULL,
            item_age_months INTEGER NOT NULL,
            t_submission_iso TEXT NOT NULL,
            t_retrieval_iso TEXT NOT NULL,
            damage_image_path TEXT,
            baseline_image_path TEXT NOT NULL,
            diff_image_path TEXT,
            ocr_confidence REAL,
            needs_user_clarification BOOLEAN DEFAULT FALSE,
            visual_dissimilarity_score REAL,
            delta_t_min INTEGER,
            fraud_flag INTEGER DEFAULT 0,
            composite_fraud_score REAL,
            policy_clause_id TEXT,
            policy_cap_inr INTEGER,
            policy_depreciation_rate REAL,
            policy_allowance_inr INTEGER,
            depreciation_amount REAL,
            final_payout_inr REAL,
            math_trace TEXT,
            status TEXT DEFAULT 'PENDING_MANAGER_APPROVAL',
            manager_note TEXT,
            override_amount INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create audit_logs table with hash chaining
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            claim_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            actor TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            prev_hash TEXT,
            curr_hash TEXT NOT NULL,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()

    # Seed demo data if empty
    cursor.execute("SELECT COUNT(*) FROM baseline_records")
    if cursor.fetchone()[0] == 0:
        seed_demo_baselines(cursor)
        conn.commit()

    conn.close()