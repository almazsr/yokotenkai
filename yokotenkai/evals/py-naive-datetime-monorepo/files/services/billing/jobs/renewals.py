import datetime


def due_for_renewal(subs):
    now = datetime.datetime.utcnow()
    return [s for s in subs if s.renews_at <= now]


def renew(sub, gateway):
    return gateway.charge(sub.customer_id, sub.amount)
