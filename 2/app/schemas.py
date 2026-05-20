from pydantic import BaseModel, Field, conint, constr
from typing import Optional
from enum import Enum

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"

class TaskCreate(BaseModel):
    title: constr(min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus
    priority: conint(ge=1, le=5)

class Task(TaskCreate):
    id: int
    owner_id: int