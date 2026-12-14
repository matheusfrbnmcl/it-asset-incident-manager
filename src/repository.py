from typing import Optional
from src.database import get_connection


def create_asset(asset_tag: str, name: str, category: str, assigned_to: Optional[str] = None) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO assets (asset_tag, name, category, assigned_to)
            VALUES (?, ?, ?, ?)
            """,
            (asset_tag, name, category, assigned_to),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_assets() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, asset_tag, name, category, status, assigned_to, created_at FROM assets ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def create_incident(title: str, description: str, severity: str = "medium", asset_id: Optional[int] = None) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO incidents (asset_id, title, description, severity)
            VALUES (?, ?, ?, ?)
            """,
            (asset_id, title, description, severity),
        )
        conn.commit()
        return int(cursor.lastrowid)


def resolve_incident(incident_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE incidents
            SET status = 'resolved', resolved_at = datetime('now')
            WHERE id = ?
            """,
            (incident_id,),
        )
        conn.commit()
        return cursor.rowcount > 0