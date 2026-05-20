from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import require_admin, get_storage
from app.storage import TaskStorage
from collections import Counter

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats")
def get_stats(
    admin: dict = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    tasks = storage._tasks.values()
    status_counts = Counter(t.status for t in tasks)
    return {
        "total_tasks": len(tasks),
        "by_status": dict(status_counts)
    }

@router.delete("/tasks/{task_id}")
def admin_delete_task(
    task_id: int,
    admin: dict = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    if storage.delete(task_id):
        return {"detail": "Task deleted successfully"}
    raise HTTPException(status_code=404, detail="Task not found")