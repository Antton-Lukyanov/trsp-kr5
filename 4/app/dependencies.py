from fastapi import HTTPException, Header, Depends
from typing import Optional
from app.storage import storage

def get_current_user(
    x_user_id: Optional[int] = Header(None),
    x_user_role: Optional[str] = Header("user")
):
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return {"id": x_user_id, "role": x_user_role}

def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user

def get_storage():
    return storage