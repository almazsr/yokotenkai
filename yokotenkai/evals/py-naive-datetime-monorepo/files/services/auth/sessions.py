from datetime import datetime, timedelta

IDLE_TIMEOUT = timedelta(hours=2)


def session_is_idle(session):
    # session.last_seen: aware UTC from the DB
    idle_for = datetime.now() - session.last_seen
    return idle_for > IDLE_TIMEOUT


def touch(session, clock):
    session.last_seen = clock()
    return session
