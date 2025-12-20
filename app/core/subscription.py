from fastapi import HTTPException

def enforce_subscription(subscription, usage, limit):
    if usage >= limit:
        raise HTTPException(403, "Subscription limit exceeded")


def enforce_invoice_limit():
    return None

