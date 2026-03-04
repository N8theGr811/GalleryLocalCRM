import sqlite3
import os
import uuid
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crm.db")

VALID_FIELDS = [
    "company_name", "status", "email1", "email2",
    "contact_name", "last_contact_date", "next_steps",
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                company_id TEXT PRIMARY KEY,
                company_name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Active',
                email1 TEXT,
                email2 TEXT,
                contact_name TEXT,
                last_contact_date TEXT,
                next_steps TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_company_name ON companies(company_name)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_status ON companies(status)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_contact_name ON companies(contact_name)")
        conn.commit()
    finally:
        conn.close()


def generate_company_id():
    return "CRM-" + uuid.uuid4().hex[:8].upper()


def _clean_optional(value):
    """Return None for empty/whitespace-only strings so NULLs are stored."""
    if value is None:
        return None
    v = str(value).strip()
    return v if v else None


def add_company(data):
    company_name = (data.get("company_name") or "").strip()
    if not company_name:
        raise ValueError("company_name is required")

    conn = get_db()
    try:
        company_id = generate_company_id()
        now = datetime.now().isoformat()
        conn.execute(
            """INSERT INTO companies
               (company_id, company_name, status, email1, email2, contact_name,
                last_contact_date, next_steps, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                company_id,
                company_name,
                data.get("status") or "Active",
                _clean_optional(data.get("email1")),
                _clean_optional(data.get("email2")),
                _clean_optional(data.get("contact_name")),
                _clean_optional(data.get("last_contact_date")),
                _clean_optional(data.get("next_steps")),
                now,
                now,
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM companies WHERE company_id = ?", (company_id,)
        ).fetchone()
        return dict(row)
    finally:
        conn.close()


def update_company(company_id, data):
    conn = get_db()
    try:
        # Check company exists first
        existing = conn.execute(
            "SELECT company_id FROM companies WHERE company_id = ?", (company_id,)
        ).fetchone()
        if not existing:
            return None

        fields = []
        values = []
        for key in VALID_FIELDS:
            if key in data:
                fields.append(f"{key} = ?")
                if key == "company_name":
                    val = (data[key] or "").strip()
                    if not val:
                        raise ValueError("company_name cannot be empty")
                    values.append(val)
                else:
                    values.append(_clean_optional(data[key]))

        if not fields:
            # No updatable fields sent — return current state
            row = conn.execute(
                "SELECT * FROM companies WHERE company_id = ?", (company_id,)
            ).fetchone()
            return dict(row)

        now = datetime.now().isoformat()
        fields.append("updated_at = ?")
        values.append(now)
        values.append(company_id)
        conn.execute(
            f"UPDATE companies SET {', '.join(fields)} WHERE company_id = ?", values
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM companies WHERE company_id = ?", (company_id,)
        ).fetchone()
        return dict(row)
    finally:
        conn.close()


def delete_company(company_id):
    conn = get_db()
    try:
        cursor = conn.execute("DELETE FROM companies WHERE company_id = ?", (company_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def get_company(company_id):
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM companies WHERE company_id = ?", (company_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def list_companies(search=None, status=None):
    conn = get_db()
    try:
        query = "SELECT * FROM companies WHERE 1=1"
        params = []
        if search:
            query += """ AND (
                company_name LIKE ? OR company_id LIKE ? OR
                contact_name LIKE ? OR email1 LIKE ? OR
                email2 LIKE ? OR next_steps LIKE ?
            )"""
            term = f"%{search}%"
            params.extend([term] * 6)
        if status:
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY updated_at DESC"
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
