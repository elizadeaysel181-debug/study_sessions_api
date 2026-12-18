from datetime import date
from typing import Any, Optional

import aiosqlite

DB_PATH = "study_sessions.db"

ALLOWED_UPDATE_FIELDS = {
    "subject",
    "organizer_name",
    "location",
    "mode",
    "max_students",
    "duration_hours",
    "session_date",
    "is_active",
}


def _row_to_dict(row: aiosqlite.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "subject": row["subject"],
        "organizer_name": row["organizer_name"],
        "location": row["location"],
        "mode": row["mode"],
        "max_students": row["max_students"],
        "duration_hours": row["duration_hours"],
        "session_date": date.fromisoformat(row["session_date"]),
        "is_active": bool(row["is_active"]),
    }


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL CHECK(length(subject) BETWEEN 2 AND 100),
                organizer_name TEXT NOT NULL CHECK(length(organizer_name) BETWEEN 2 AND 60),
                location TEXT NOT NULL CHECK(length(location) BETWEEN 2 AND 120),
                mode TEXT NOT NULL CHECK(mode IN ('in_person', 'online')),
                max_students INTEGER NOT NULL CHECK(max_students BETWEEN 2 AND 30),
                duration_hours REAL NOT NULL CHECK(duration_hours > 0 AND duration_hours <= 6),
                session_date TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1))
            )
            """
        )
        await conn.commit()


async def create_session(data: dict[str, Any]) -> dict[str, Any]:
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """
            INSERT INTO sessions (
                subject, organizer_name, location, mode,
                max_students, duration_hours, session_date, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["subject"],
                data["organizer_name"],
                data["location"],
                data["mode"],
                data["max_students"],
                data["duration_hours"],
                data["session_date"].isoformat(),
                int(data["is_active"]),
            ),
        )
        await conn.commit()
        session_id = cursor.lastrowid
        cursor = await conn.execute(
            "SELECT * FROM sessions WHERE id = ?",
            (session_id,),
        )
        row = await cursor.fetchone()
        assert row is not None
        return _row_to_dict(row)


async def get_all_sessions(
    mode: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> list[dict[str, Any]]:
    query = "SELECT * FROM sessions"
    conditions: list[str] = []
    params: list[Any] = []

    if mode is not None:
        conditions.append("mode = ?")
        params.append(mode)
    if is_active is not None:
        conditions.append("is_active = ?")
        params.append(int(is_active))

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY session_date ASC, id ASC"

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(query, tuple(params))
        rows = await cursor.fetchall()
        return [_row_to_dict(row) for row in rows]


async def get_session_by_id(session_id: int) -> Optional[dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            "SELECT * FROM sessions WHERE id = ?",
            (session_id,),
        )
        row = await cursor.fetchone()
        return _row_to_dict(row) if row is not None else None


async def update_session(
    session_id: int,
    updates: dict[str, Any],
) -> Optional[dict[str, Any]]:
    filtered = {k: v for k, v in updates.items() if k in ALLOWED_UPDATE_FIELDS}
    if not filtered:
        return await get_session_by_id(session_id)

    set_clauses: list[str] = []
    params: list[Any] = []
    for key, value in filtered.items():
        if key == "session_date" and isinstance(value, date):
            value = value.isoformat()
        elif key == "is_active" and isinstance(value, bool):
            value = int(value)
        set_clauses.append(f"{key} = ?")
        params.append(value)

    params.append(session_id)
    query = f"UPDATE sessions SET {', '.join(set_clauses)} WHERE id = ?"

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(query, tuple(params))
        await conn.commit()
        if cursor.rowcount == 0:
            return None
        cursor = await conn.execute(
            "SELECT * FROM sessions WHERE id = ?",
            (session_id,),
        )
        row = await cursor.fetchone()
        return _row_to_dict(row) if row is not None else None


async def delete_session(session_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as conn:
        cursor = await conn.execute(
            "DELETE FROM sessions WHERE id = ?",
            (session_id,),
        )
        await conn.commit()
        return cursor.rowcount > 0