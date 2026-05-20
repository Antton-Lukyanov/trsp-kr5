from fastapi import APIRouter, HTTPException, Header, Depends
from typing import Optional, List
from app.schemas import TaskCreate, Task
from app.storage import storage

router = APIRouter(prefix="/tasks", tags=["tasks"])

def get_user_id(x_user_id: Optional[int] = Header(None)) -> int:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return x_user_id

@router.post("/", status_code=201)
def create_task(task_data: TaskCreate, user_id: int = Depends(get_user_id)) -> Task:
    return storage.create(task_data, user_id)

@router.get("/")
def list_tasks(
    user_id: int = Depends(get_user_id),
    status: Optional[str] = None,
    min_priority: Optional[int] = None
) -> List[Task]:
    return storage.get_by_owner(user_id, status, min_priority)

@router.get("/{task_id}")
def get_task(task_id: int, user_id: int = Depends(get_user_id)) -> Task:
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status")
def update_task_status(task_id: int, status_data: dict, user_id: int = Depends(get_user_id)) -> Task:
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = storage.update_status(task_id, status_data["status"])
    return updated

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, user_id: int = Depends(get_user_id)):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)