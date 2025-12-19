from datetime import datetime, timedelta
from jose import jwt

SECRET_KEY = "CHANGE_ME"
ALGORITHM = "HS256"

def create_token(user_id: str, tenant_id: str, plan: str):
    payload = {
        "sub": user_id,
        "tenant": tenant_id,
        "plan": plan,
        "exp": datetime.utcnow() + timedelta(hours=8)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
