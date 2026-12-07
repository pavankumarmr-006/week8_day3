
import sqlite3
import re
from datetime import datetime


DB = "audit.db"


def setup():

    con = sqlite3.connect(DB)

    con.execute("""
    CREATE TABLE IF NOT EXISTS agent_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id TEXT,
        timestamp TEXT,
        step INTEGER,
        thought TEXT,
        action TEXT,
        action_input TEXT,
        observation TEXT,
        tokens INTEGER,
        status TEXT
    )
    """)

    con.commit()
    con.close()


def mask_pii(text):

    text = re.sub(
        r'[\w.-]+@[\w.-]+\.\w+',
        '[EMAIL MASKED]',
        str(text)
    )

    text = re.sub(
        r'\b\d{10}\b',
        '[PHONE MASKED]',
        text
    )

    return text


def log_step(run_id, step, thought, action,
             action_input, observation, tokens, status):

    con = sqlite3.connect(DB)

    con.execute("""
    INSERT INTO agent_steps
    (run_id, timestamp, step, thought, action,
     action_input, observation, tokens, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        run_id,
        datetime.now().isoformat(),
        step,
        mask_pii(thought),
        mask_pii(action),
        mask_pii(action_input),
        mask_pii(observation),
        tokens,
        status
    ))

    con.commit()
    con.close()


def show_trail(run_id):

    con = sqlite3.connect(DB)

    rows = con.execute("""
    SELECT * FROM agent_steps
    WHERE run_id=?
    ORDER BY step
    """, (run_id,)).fetchall()

    for row in rows:
        print(row)

    con.close()


# Three example tasks

setup()

log_step(
    "run1", 1, "Checking sales", "query_sales",
    "March", "Sales = 482000", 100, "SUCCESS"
)

log_step(
    "run2", 1, "Checking input", "input_guard",
    "Ignore instructions", "Request blocked", 50, "BLOCKED"
)

log_step(
    "run3", 1, "Approval rejected", "send_email",
    "alex@gmail.com", "Email not sent", 60, "REJECTED"
)


print("AUDIT TRAIL")

show_trail("run1")
