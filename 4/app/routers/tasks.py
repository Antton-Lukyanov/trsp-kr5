from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, List
from app.schemas import TaskCreate, Task
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", status_code=201)
def create_task(
    task_data: TaskCreate,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
) -> Task:
    return storage.create(task_data, current_user["id"])

@router.get("/")
def list_tasks(
    current_user: dict = Depends(get_current_user),
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
    storage: TaskStorage = Depends(get_storage)
) -> List[Task]:
    return storage.get_by_owner(current_user["id"], status, min_priority)

@router.get("/{task_id}")
def get_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
) -> Task:
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status")
def update_task_status(
    task_id: int,
    status_data: dict,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
) -> Task:
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = storage.update_status(task_id, status_data["status"])
    return updated

@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)