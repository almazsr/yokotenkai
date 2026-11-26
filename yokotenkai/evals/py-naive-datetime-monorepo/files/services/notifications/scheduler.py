from datetime import datetime, timezone


def should_send(reminder):
    # Correct: aware UTC on both sides.
    return datetime.now(timezone.utc) >= reminder.send_at
