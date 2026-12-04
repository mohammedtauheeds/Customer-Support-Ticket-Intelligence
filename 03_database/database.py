"""SQLite persistence and team-based access helpers for Support Ticket Intelligence."""
from pathlib import Path
import hashlib, hmac, os, secrets, sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "03_database" / "support_tickets.db"

TEAM_BY_CATEGORY = {
    "No Internet / Connection Down": "No Internet Team",
    "Slow Speed": "Slow Internet Team",
    "Billing Dispute": "Billing Team",
    "Payment Failure": "Payment Team",
    "Router / Device Issue": "Device Support Team",
    "New Connection": "New Connection Team",
    "Plan Change / Upgrade": "Account Support Team",
    "Relocation / Shifting": "Field Service Team",
    "Technician Complaint": "Field Service Team",
    "Disconnection Request": "Account Support Team",
    "Static IP / Business": "Business Support Team",
    "OTT / Add-on Services": "Account Support Team",
}
TEAMS = sorted(set(TEAM_BY_CATEGORY.values())) + ["General Support Team"]
STATUSES = ["Open", "In Progress", "Resolved"]

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return salt.hex() + "$" + digest.hex()

def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 310_000)
        return hmac.compare_digest(actual.hex(), digest_hex)
    except Exception:
        return False

def create_database():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'staff',
            team TEXT,
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            external_ticket_id TEXT UNIQUE,
            customer_name TEXT,
            customer_email TEXT,
            customer_ref TEXT,
            subject TEXT NOT NULL,
            description TEXT,
            category TEXT,
            priority TEXT,
            summary TEXT,
            suggested_reply TEXT,
            status TEXT NOT NULL DEFAULT 'Open',
            assigned_team TEXT NOT NULL DEFAULT 'General Support Team',
            assigned_staff_id TEXT,
            city TEXT,
            channel TEXT,
            first_response_minutes REAL,
            resolution_hours REAL,
            csat_score TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS app_meta (key TEXT PRIMARY KEY, value TEXT);
        """)
        # Safe schema migrations for an existing local SQLite file.
        existing_columns = {r["name"] for r in conn.execute("PRAGMA table_info(tickets)").fetchall()}
        for column, definition in [
            ("first_response_minutes", "REAL"),
            ("resolution_hours", "REAL"),
            ("csat_score", "TEXT"),
        ]:
            if column not in existing_columns:
                conn.execute(f"ALTER TABLE tickets ADD COLUMN {column} {definition}")
        # Demo accounts are created only on first run. Change their passwords after login.
        count = conn.execute("SELECT COUNT(*) FROM staff").fetchone()[0]
        if count == 0:
            demo = [
                ("ADM001", "System Administrator", "Admin@12345", "admin", None),
                ("NIN001", "No Internet Staff", "Team@12345", "staff", "No Internet Team"),
                ("SLW001", "Slow Internet Staff", "Team@12345", "staff", "Slow Internet Team"),
                ("PAY001", "Payment Staff", "Team@12345", "staff", "Payment Team"),
                ("BIL001", "Billing Staff", "Team@12345", "staff", "Billing Team"),
                ("DEV001", "Device Support Staff", "Team@12345", "staff", "Device Support Team"),
                ("FLD001", "Field Service Staff", "Team@12345", "staff", "Field Service Team"),
            ]
            conn.executemany(
                "INSERT INTO staff(staff_id,full_name,password_hash,role,team) VALUES(?,?,?,?,?)",
                [(sid, name, hash_password(pw), role, team) for sid,name,pw,role,team in demo]
            )
        # Import the supplied historical dataset once, without customer names/emails.
        imported = conn.execute("SELECT value FROM app_meta WHERE key='historical_import_v1'").fetchone()
        csv_path = PROJECT_ROOT / "01_initial_data" / "cleaned ticket24-25.csv"
        if not imported and csv_path.exists():
            try:
                frame = pd.read_csv(csv_path).fillna("")
                for _, row in frame.iterrows():
                    category = str(row.get("category", "")).strip()
                    if not category or category == "No category provided":
                        continue
                    ext_id = str(row.get("ticket_id", "")).strip()
                    if not ext_id:
                        continue
                    team = TEAM_BY_CATEGORY.get(category, "General Support Team")
                    conn.execute("""INSERT OR IGNORE INTO tickets
                        (external_ticket_id,customer_ref,subject,description,category,priority,status,
                         assigned_team,city,channel,first_response_minutes,resolution_hours,csat_score,created_at)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (ext_id, str(row.get("customer_id","")), str(row.get("subject","")),
                         str(row.get("body","")), category, str(row.get("priority","Medium")).title(),
                         ("Resolved" if str(row.get("status","Open")).title() in ("Closed","Resolved")
                          else "Open" if str(row.get("status","Open")).title()=="Reopened"
                          else str(row.get("status","Open")).title()),
                         team, str(row.get("city","")), str(row.get("channel","")),
                         pd.to_numeric(row.get("first_response_minutes"),errors="coerce"),
                         pd.to_numeric(row.get("resolution_hours"),errors="coerce"),
                         str(row.get("csat_score","")), str(row.get("created_at",""))))
                conn.execute("INSERT OR REPLACE INTO app_meta(key,value) VALUES('historical_import_v1','done')")
            except Exception:
                # Leave marker unset so import can be retried after fixing a malformed CSV.
                raise

def get_staff(staff_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM staff WHERE staff_id=? AND active=1", (staff_id.strip().upper(),)).fetchone()
        return dict(row) if row else None

def authenticate(staff_id, password):
    user = get_staff(staff_id)
    if user and verify_password(password, user["password_hash"]):
        return {k:user[k] for k in ("staff_id","full_name","role","team")}
    return None

def change_staff_password(staff_id, new_password):
    if len(new_password) < 10:
        raise ValueError("Password must contain at least 10 characters.")
    with get_connection() as conn:
        conn.execute("UPDATE staff SET password_hash=? WHERE staff_id=?",
                     (hash_password(new_password), staff_id.upper()))

def list_staff():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT staff_id,full_name,role,team,active,created_at FROM staff ORDER BY role,team,staff_id"
        ).fetchall()]

def add_staff(staff_id, full_name, password, team, role="staff"):
    staff_id = staff_id.strip().upper()
    if not staff_id or not full_name.strip():
        raise ValueError("Staff ID and full name are required.")
    if len(password) < 10:
        raise ValueError("Temporary password must contain at least 10 characters.")
    if role not in ("admin","staff"):
        raise ValueError("Invalid role.")
    if role == "staff" and team not in TEAMS:
        raise ValueError("Choose a valid team.")
    with get_connection() as conn:
        conn.execute("INSERT INTO staff(staff_id,full_name,password_hash,role,team) VALUES(?,?,?,?,?)",
                     (staff_id,full_name.strip(),hash_password(password),role,None if role=="admin" else team))

def set_staff_active(staff_id, active):
    with get_connection() as conn:
        conn.execute("UPDATE staff SET active=? WHERE staff_id=?", (1 if active else 0, staff_id.upper()))

def assign_team(category):
    return TEAM_BY_CATEGORY.get(str(category or "").strip(), "General Support Team")

def save_ticket(ticket_data):
    category = ticket_data.get("category") or "Unclassified"
    team = ticket_data.get("assigned_team") or assign_team(category)
    with get_connection() as conn:
        cur = conn.execute("""INSERT INTO tickets
            (customer_name,customer_email,subject,description,category,priority,summary,suggested_reply,
             status,assigned_team,city,channel)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (ticket_data.get("customer_name"),ticket_data.get("customer_email"),
             ticket_data.get("subject") or "Untitled",ticket_data.get("description",""),
             category,ticket_data.get("priority","Medium"),ticket_data.get("summary",""),
             ticket_data.get("suggested_reply",""),ticket_data.get("status","Open"),team,
             ticket_data.get("city"),ticket_data.get("channel")))
        return cur.lastrowid

def get_all_tickets():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM tickets ORDER BY datetime(created_at) DESC,id DESC").fetchall()]

def get_tickets_for_team(team):
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM tickets WHERE assigned_team=? ORDER BY datetime(created_at) DESC,id DESC", (team,)
        ).fetchall()]

def get_ticket_counts():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT assigned_team,status,priority,COUNT(*) AS count FROM tickets GROUP BY assigned_team,status,priority")]

def update_ticket_status(ticket_id, status, allowed_team=None):
    if status not in STATUSES:
        raise ValueError("Invalid ticket status.")
    with get_connection() as conn:
        if allowed_team:
            cur = conn.execute("UPDATE tickets SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=? AND assigned_team=?",
                               (status,int(ticket_id),allowed_team))
        else:
            cur = conn.execute("UPDATE tickets SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                               (status,int(ticket_id)))
        if cur.rowcount == 0:
            raise ValueError("Ticket not found or you do not have permission to update it.")

def admin_assign_ticket(ticket_id, team):
    if team not in TEAMS:
        raise ValueError("Invalid team.")
    with get_connection() as conn:
        cur = conn.execute("UPDATE tickets SET assigned_team=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                           (team,int(ticket_id)))
        if cur.rowcount == 0:
            raise ValueError("Ticket not found.")
