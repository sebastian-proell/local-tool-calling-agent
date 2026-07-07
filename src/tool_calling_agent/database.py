"""SQLite demo database used by the ``query_database`` tool.

This module simulates a small "company" database with three tables
(``employees``, ``projects``, ``tutor_sessions``) so the agent has a
structured data source to query via SQL, alongside the unstructured RAG
knowledge base (see ``rag.py``). It is intentionally simple: no migrations,
no ORM, just plain ``sqlite3``.

Typical usage:
    >>> from tool_calling_agent.database import get_db
    >>> conn = get_db()
    >>> conn.execute("SELECT * FROM employees").fetchall()
"""

import sqlite3
import streamlit as st

from tool_calling_agent.config import DB_IN_MEMORY


def init_database() -> sqlite3.Connection:
    """Create a fresh SQLite database and populate it with sample data.

    Depending on :data:`config.DB_IN_MEMORY`, this either opens an
    in-memory SQLite database (``:memory:``, the default — nothing is
    persisted between runs) or a local ``company.db`` file. Any existing
    ``employees``, ``projects``, and ``tutor_sessions`` tables are dropped
    and recreated so the schema always matches the ``CREATE TABLE``
    statements below, then reseeded with fixed demo rows.

    Note:
        This function itself is not cached — every call rebuilds the
        database from scratch. Use :func:`get_db` instead of calling this
        directly, since that wraps it in ``st.cache_resource`` so the
        rebuild only happens once per Streamlit session.

    Returns:
        sqlite3.Connection: An open connection to the freshly initialized
        database, with ``check_same_thread=False`` so it can safely be
        reused across Streamlit's script reruns.
    """
    if DB_IN_MEMORY:
        conn = sqlite3.connect(":memory:", check_same_thread=False)
    else:
        conn = sqlite3.connect("company.db", check_same_thread=False)

    cur = conn.cursor()

    # Reset tables so the schema always matches the code below.
    # Since get_db() is cached, this only runs once per app session
    # (or again after the "Reload Agent" button clears the cache).
    cur.execute("DROP TABLE IF EXISTS employees")
    cur.execute("DROP TABLE IF EXISTS projects")
    cur.execute("DROP TABLE IF EXISTS tutor_sessions")

    # --- Create tables ---

    # Company staff. Referenced by projects.lead and tutor_sessions.tutor
    # (informally, via matching name strings — there are no foreign keys
    # in this simplified demo schema).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY,
            name TEXT,
            role TEXT,
            department TEXT,
            start_date TEXT,
            location TEXT
        )
    """)

    # Internal projects. Pairs with the qualitative project descriptions
    # in the knowledge base (see resources/knowledge_base/company_projects.md)
    # so the agent can decide between RAG and SQL depending on the question.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY,
            name TEXT,
            status TEXT,
            lead TEXT,
            budget REAL,
            start_date TEXT
        )
    """)

    # Tutoring sessions, used to demonstrate date/text filtering with SQL
    # (e.g. WHERE date LIKE '2026-05%' or WHERE topic LIKE '%RAG%').
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tutor_sessions (
            id INTEGER PRIMARY KEY,
            date TEXT,
            topic TEXT,
            tutor TEXT,
            students INTEGER,
            difficulty TEXT
        )
    """)

    # --- Seed sample data (only if the table is still empty) ---
    # Guards against duplicate inserts if init_database() were ever called
    # against an already-populated persistent (DB_IN_MEMORY=False) database.
    cur.execute("SELECT COUNT(*) FROM employees")
    if cur.fetchone()[0] == 0:
        cur.executemany("""
            INSERT INTO employees (id, name, role, department, start_date, location)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "Anna Müller", "Data Engineer", "Data Platform", "2024-01-15", "Berlin"),
            (2, "Max Schmidt", "AI Engineer", "AI Automation", "2023-09-01", "Munich"),
            (3, "Lisa Chen", "ML Engineer", "Machine Learning", "2024-03-20", "Remote"),
            (4, "Tom Weber", "Data Analyst", "Analytics", "2022-11-10", "Hamburg"),
            (5, "Sara Patel", "AI Automation Specialist", "AI Automation", "2024-06-01", "Berlin"),
        ])

        cur.executemany("""
            INSERT INTO projects (id, name, status, lead, budget, start_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "AgentFlow", "Pilot", "Max Schmidt", 85000, "2026-02-01"),
            (2, "DataHub 2.0", "In Progress", "Anna Müller", 120000, "2026-01-10"),
            (3, "TutorAssist AI", "Planning", "Sara Patel", 45000, "2026-07-01"),
        ])

        cur.executemany("""
            INSERT INTO tutor_sessions (id, date, topic, tutor, students, difficulty)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "2026-04-28", "LangChain Tool Calling", "Hannes Müller", 18, "Medium"),
            (2, "2026-05-02", "RAG with Chroma + Ollama", "Anna Schmidt", 12, "Advanced"),
            (3, "2026-05-12", "RAG Best Practices", "Max Weber", 22, "Advanced"),
            (4, "2026-06-05", "SQL for Data Analysts", "Tom Weber", 25, "Beginner"),
        ])

        conn.commit()

    return conn


@st.cache_resource(show_spinner="Initializing demo database...")
def get_db() -> sqlite3.Connection:
    """Return a cached, ready-to-query SQLite connection.

    This is the function the rest of the app (notably
    :func:`tools.query_database`) should call instead of
    :func:`init_database` directly. It wraps ``init_database()`` in
    Streamlit's ``st.cache_resource``, so the (re)creation and reseeding of
    the demo tables only happens once per app session rather than on every
    single query — which matters both for performance and so an
    in-memory database (:data:`config.DB_IN_MEMORY` ``= True``) doesn't get
    wiped between two queries in the same conversation.

    Clicking "Reload Agent" in the Streamlit sidebar calls
    ``st.cache_resource.clear()``, which invalidates this cache and forces
    a fresh rebuild on the next call.

    Returns:
        sqlite3.Connection: A cached, open connection to the demo database.
    """
    return init_database()
