# ==============================================================
# Slowest Queries Visualization (Mock Data) — Fully Commented
# --------------------------------------------------------------
# What this script does:
#   1) Builds a mock DataFrame that looks like a slow-query DMV output.
#   2) Creates a *single* clean horizontal bar chart:
#        - Human-readable durations on the x-axis (mm:ss or hh:mm:ss)
#        - Light gridlines to improve readability
#        - Right-side labels that include duration + a short query preview
#   3) Displays a table with full query text and status:
#        - Uses ChatGPT notebook helper "display_dataframe_to_user" if present
#        - Otherwise falls back to printing or saving to a file
#
# Notes:
#   * No explicit colors/styles are set (neutral default matplotlib look).
#   * Exactly one plot/figure is created (no subplots for the chart).
#   * If you prefer your earlier GridSpec layout with an embedded table,
#     you can keep that; the formatting helpers from this script still apply.
# ==============================================================

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from datetime import datetime, timedelta
from textwrap import shorten

# --------------------------------------------------------------
# 1) Create a mock dataset resembling DMV / monitoring output
# --------------------------------------------------------------
def generate_mock_slow_queries():
    """
    Create a DataFrame that *mimics* a DMV/sys view of slow sessions/queries.

    Columns:
      - session_id: string ID of the session (e.g., SPID in SQL Server)
      - status: session status ("running", "suspended", etc.)
      - start_time: when the statement began (now - elapsed)
      - total_elapsed_time: how long it has been running (milliseconds)
      - query_text: the SQL text/command associated with the session

    Replace this function with your actual DMV/monitoring query to go live.
    """
    now = datetime.now()
    rows = []

    # Each tuple is: (status, total_elapsed_time_ms, query_text)
    queries = [
        ("running",   450000, "SELECT * FROM Orders WHERE OrderDate > '2025-01-01'"),
        ("running",   430000, "UPDATE Inventory SET Qty = Qty - 1 WHERE ProductID = 42"),
        ("suspended", 415000, "DELETE FROM Customer WHERE Country = 'US'"),
        ("running",   390000, "EXEC usp_RecalculateMetrics"),
        ("running",   380000, "SELECT COUNT(*) FROM Sales"),
        ("running",   360000, "INSERT INTO Archive SELECT * FROM Transactions"),
        ("running",   350000, "SELECT * FROM Products p JOIN Categories c ON p.CategoryID = c.CategoryID"),
        ("running",   340000, "SELECT TOP 1000 * FROM Logs ORDER BY LogDate DESC"),
        ("running",   330000, "ALTER INDEX ALL ON Sales REBUILD"),
        ("running",   320000, "SELECT * FROM Users WHERE LastLogin < GETDATE() - 30")
    ]

    # Build rows with a synthetic start_time by subtracting elapsed from "now"
    for i, (status, elapsed_ms, query) in enumerate(queries, start=101):
        rows.append({
            "session_id": str(i),
            "status": status,
            "start_time": now - timedelta(milliseconds=elapsed_ms),
            "total_elapsed_time": elapsed_ms,
            "query_text": query
        })

    return pd.DataFrame(rows)

# --------------------------------------------------------------
# 2) Helper to format milliseconds as mm:ss or hh:mm:ss
#    - Keeps the axis readable and friendly for humans
# --------------------------------------------------------------
def ms_to_hms(ms: int) -> str:
    """
    Convert milliseconds to a compact string:
      - If duration < 1 hour => mm:ss
      - Else => hh:mm:ss
    """
    seconds = int(round(ms / 1000.0))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

# --------------------------------------------------------------
# 3) Prepare the data
#    - Add a human-readable duration column for table/labels
#    - Sort ascending so the "largest" ends up visually on top
#      after we invert the y-axis (to look like a Top N list)
# --------------------------------------------------------------
df = generate_mock_slow_queries()
df["elapsed_hms"] = df["total_elapsed_time"].apply(ms_to_hms)
df_sorted = df.sort_values("total_elapsed_time", ascending=True)

# --------------------------------------------------------------
# 4) Build the chart (single axes, no subplots)
#    - Horizontal bars
#    - X-axis formatted with our ms_to_hms helper
#    - Right-side annotations that include time + short query preview
# --------------------------------------------------------------
fig = plt.figure(figsize=(12, 7))
ax = plt.gca()

# Draw bars: y = session_id, width = total elapsed ms
ax.barh(df_sorted["session_id"], df_sorted["total_elapsed_time"])

# Titles/labels: slightly larger title; keep labels concise
ax.set_title("Top 10 Slowest Queries (Mock Data)", fontsize=16, pad=12)
ax.set_xlabel("Elapsed Time", fontsize=12)
ax.set_ylabel("Session ID", fontsize=12)

# Format x-axis ticks using our milliseconds → hh:mm:ss formatter
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: ms_to_hms(int(x))))

# Light x-grid helps compare durations without cluttering the plot
ax.grid(True, axis="x", linestyle="--", linewidth=0.8, alpha=0.6)

# Add a right-side label on each bar: "<duration>  |  <short query>"
# - We use textwrap.shorten to keep labels from getting overly long.
# - The label is placed just past the bar end (1% further to the right).
for idx, (sid, elapsed, qtxt, friendly) in enumerate(
    zip(
        df_sorted["session_id"],
        df_sorted["total_elapsed_time"],
        df_sorted["query_text"],
        df_sorted["elapsed_hms"]
    )
):
    ax.text(
        elapsed * 1.01,  # nudge the text a bit past the bar end
        idx,             # aligned with the bar's y-position
        f"{friendly}  |  {shorten(qtxt, width=60, placeholder='…')}",
        va="center",
        ha="left",
        fontsize=9
    )

# Invert y-axis so the longest elapsed time (last in ascending sort)
# appears at the top — this reads like a "Top slowest" list.
ax.invert_yaxis()

# Tight layout prevents label/title cutoffs
plt.tight_layout()

# Render the single-axes figure
plt.show()

# --------------------------------------------------------------
# 5) Present a table with full details for copy/search/export
#    - We prefer an interactive viewer if available in your environment.
#    - Otherwise, we print to console (and you can also save to Excel/CSV).
# --------------------------------------------------------------
display_cols = ["session_id", "status", "elapsed_hms", "query_text"]

# Build a clean, user-facing table with friendlier column names
display_df = (
    df_sorted[display_cols]
    .rename(columns={
        "session_id": "Session ID",
        "status": "Status",
        "elapsed_hms": "Elapsed (hh:mm:ss)",
        "query_text": "Query Text"
    })
    .reset_index(drop=True)
)


# If running locally without it, we fall back to printing or saving.
try:
    from caas_jupyter_tools import display_dataframe_to_user
    display_dataframe_to_user("Slowest Queries (Mock Data)", display_df)
except Exception:
    # Fallback 1: clear, nicely formatted console output
    print(display_df.to_string(index=False))
    # Fallback 2: save to a file you can open/share later (uncomment if useful)
    # display_df.to_excel("slow_queries.xlsx", index=False)
    # display_df.to_csv("slow_queries.csv", index=False)