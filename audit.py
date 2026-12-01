from datetime import datetime, timezone


def log_event(
    conn,
    actor: str,
    action: str,
    table_name: str = "",
    record_id=None,
    details: str = "",
):
    """
    Пишет событие в audit_log.

    Важно:
    - эта функция только делает INSERT;
    - commit вызывает вызывающий код.
    """
    conn.execute(
        """
        INSERT INTO audit_log (
            ts,
            actor,
            action,
            table_name,
            record_id,
            details
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now(timezone.utc).isoformat(),
            str(actor)[:200],
            str(action)[:200],
            str(table_name)[:100],
            record_id,
            str(details)[:1000],
        ),
    )