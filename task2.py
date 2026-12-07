
import sqlite3
import json
from datetime import datetime

from fastapi import FastAPI, HTTPException

app = FastAPI()

DB = "actions.db"


def setup():

    con = sqlite3.connect(DB)

    con.execute("""
    CREATE TABLE IF NOT EXISTS pending_actions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id TEXT,
        tool TEXT,
        args TEXT,
        status TEXT,
        created_at TEXT
    )
    """)

    con.execute("""
    CREATE TABLE IF NOT EXISTS agent_runs (
        run_id TEXT PRIMARY KEY,
        state TEXT
    )
    """)

    con.commit()
    con.close()


setup()


def create_pending():

    con = sqlite3.connect(DB)

    cur = con.execute("""
    INSERT INTO pending_actions
    (run_id, tool, args, status, created_at)
    VALUES (?, ?, ?, ?, ?)
    """, (
        "run-1",
        "send_email",
        json.dumps({"to": "manager@example.com"}),
        "PENDING",
        datetime.now().isoformat()
    ))

    con.execute("""
    INSERT OR REPLACE INTO agent_runs
    VALUES (?, ?)
    """, ("run-1", "PAUSED"))

    action_id = cur.lastrowid

    con.commit()
    con.close()

    return action_id


@app.post("/demo")
def demo():

    action_id = create_pending()

    return {
        "message": "Approval required",
        "action_id": action_id
    }


@app.get("/pending-actions")
def get_pending():

    con = sqlite3.connect(DB)

    rows = con.execute("""
    SELECT * FROM pending_actions
    WHERE status='PENDING'
    """).fetchall()

    con.close()

    return rows


@app.post("/pending-actions/{action_id}/approve")
def approve(action_id: int):

    con = sqlite3.connect(DB)

    row = con.execute("""
    SELECT run_id, tool, args, status
    FROM pending_actions WHERE id=?
    """, (action_id,)).fetchone()

    if not row:
        con.close()
        raise HTTPException(404, "Action not found")

    if row[3] != "PENDING":
        con.close()
        raise HTTPException(400, "Action is not pending")

    run_id, tool, args, status = row

    if tool == "send_email":
        print("Mock email sent to:", json.loads(args)["to"])

    con.execute("""
    UPDATE pending_actions
    SET status='APPROVED' WHERE id=?
    """, (action_id,))

    con.execute("""
    UPDATE agent_runs
    SET state='COMPLETED' WHERE run_id=?
    """, (run_id,))

    con.commit()
    con.close()

    return {
        "message": "Email sent (mock)",
        "run_status": "COMPLETED"
    }


@app.post("/pending-actions/{action_id}/reject")
def reject(action_id: int):

    con = sqlite3.connect(DB)

    row = con.execute("""
    SELECT run_id, status
    FROM pending_actions WHERE id=?
    """, (action_id,)).fetchone()

    if not row:
        con.close()
        raise HTTPException(404, "Action not found")

    if row[1] != "PENDING":
        con.close()
        raise HTTPException(400, "Action is not pending")

    con.execute("""
    UPDATE pending_actions
    SET status='REJECTED' WHERE id=?
    """, (action_id,))

    con.execute("""
    UPDATE agent_runs
    SET state='COMPLETED' WHERE run_id=?
    """, (row[0],))

    con.commit()
    con.close()

    return {
        "message": "Email not sent (rejected)",
        "run_status": "COMPLETED"
    }
