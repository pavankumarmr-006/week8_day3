
import sqlite3
from datetime import datetime, timedelta


DB = "usage.db"

MAX_TOKENS = 1000
MAX_STEPS = 15
MAX_RUNS = 5

DAILY_COST_LIMIT = 0.05


def setup():

    con = sqlite3.connect(DB)

    con.execute("""
    CREATE TABLE IF NOT EXISTS usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        run_id TEXT,
        created_at TEXT,
        tokens INTEGER,
        steps INTEGER,
        cost REAL,
        status TEXT
    )
    """)

    con.commit()
    con.close()


def start_run(user_id, run_id):

    con = sqlite3.connect(DB)

    one_hour_ago = (
        datetime.now() - timedelta(hours=1)
    ).isoformat()

    count = con.execute("""
    SELECT COUNT(*) FROM usage
    WHERE user_id=? AND created_at>=?
    """, (user_id, one_hour_ago)).fetchone()[0]

    if count >= MAX_RUNS:
        con.close()
        print("429: Hourly run limit exceeded")
        return False

    con.execute("""
    INSERT INTO usage
    (user_id, run_id, created_at, tokens, steps, cost, status)
    VALUES (?, ?, ?, 0, 0, 0, 'RUNNING')
    """, (
        user_id,
        run_id,
        datetime.now().isoformat()
    ))

    con.commit()
    con.close()

    return True


def run_agent(user_id, run_id, runaway=False):

    if not start_run(user_id, run_id):
        return

    tokens = 0
    steps = 0

    while True:

        steps += 1
        tokens += 80

        if tokens > MAX_TOKENS:
            status = "budget_exceeded"
            break

        if runaway and steps >= MAX_STEPS:
            status = "budget_exceeded"
            break

        if not runaway and steps == 3:
            status = "completed"
            break

        if runaway:
            print("Tool requests another call...")

    cost = tokens * 0.00001

    con = sqlite3.connect(DB)

    con.execute("""
    UPDATE usage
    SET tokens=?, steps=?, cost=?, status=?
    WHERE run_id=?
    """, (tokens, steps, cost, status, run_id))

    con.commit()
    con.close()

    print(
        f"Run {run_id}: Steps={steps}, "
        f"Tokens={tokens}, Status={status}"
    )


def show_usage():

    con = sqlite3.connect(DB)

    rows = con.execute("""
    SELECT user_id, COUNT(*), SUM(tokens), SUM(cost)
    FROM usage
    GROUP BY user_id
    """).fetchall()

    total_cost = con.execute("""
    SELECT SUM(cost) FROM usage
    """).fetchone()[0] or 0

    con.close()

    print("\nUSAGE REPORT")

    for row in rows:
        print(row)

    print("Total cost:", total_cost)

    if total_cost > DAILY_COST_LIMIT:
        print("DAILY COST ALERT: Limit exceeded!")


setup()


print("TESTING HOURLY LIMIT")

for i in range(1, 7):
    run_agent("user1", f"run{i}")


print("\nTESTING RUNAWAY LOOP")

run_agent("user2", "runaway1", runaway=True)


print("\nFINAL USAGE")

show_usage()
