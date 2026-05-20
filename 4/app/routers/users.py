from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me")
def get_current_user_info(current_user: dict = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}")
def get_user_by_id(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    tasks = storage.get_by_owner(user_id)
    return {"id": user_id, "task_count": len(tasks)}