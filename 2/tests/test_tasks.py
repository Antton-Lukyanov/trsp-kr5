import pytest
from app.storage import storage

def test_create_task_success(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Test task",
            "description": "Test description",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Test task"
    assert data["owner_id"] == 10

def test_create_task_title_too_short(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "ab",
            "description": "Test",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 422

def test_create_task_no_user_id(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Test task",
            "description": "Test",
            "status": "todo",
            "priority": 3
        }
    )
    assert response.status_code == 401

def test_user_sees_only_own_tasks(client):
    client.post("/tasks/", json={"title": "User10 task", "status": "todo", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "User20 task", "status": "todo", "priority": 3}, headers={"X-User-Id": "20"})
    
    response = client.get("/tasks/", headers={"X-User-Id": "10"})
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "User10 task"

def test_filter_tasks_by_status_and_priority(client):
    client.post("/tasks/", json={"title": "Low priority", "status": "todo", "priority": 2}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "High priority", "status": "todo", "priority": 4}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "Done task", "status": "done", "priority": 5}, headers={"X-User-Id": "10"})
    
    response = client.get("/tasks/?status=todo&min_priority=3", headers={"X-User-Id": "10"})
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "High priority"

def test_update_status_success(client):
    client.post("/tasks/", json={"title": "Task", "status": "todo", "priority": 3}, headers={"X-User-Id": "10"})
    
    response = client.patch("/tasks/1/status", json={"status": "done"}, headers={"X-User-Id": "10"})
    assert response.status_code == 200
    assert response.json()["status"] == "done"

def test_get_foreign_task_404(client):
    client.post("/tasks/", json={"title": "User10 task", "status": "todo", "priority": 3}, headers={"X-User-Id": "10"})
    
    response = client.get("/tasks/1", headers={"X-User-Id": "20"})
    assert response.status_code == 404

def test_delete_task_success(client):
    client.post("/tasks/", json={"title": "Task to delete", "status": "todo", "priority": 3}, headers={"X-User-Id": "10"})
    
    response = client.delete("/tasks/1", headers={"X-User-Id": "10"})
    assert response.status_code == 204
    
    get_response = client.get("/tasks/1", headers={"X-User-Id": "10"})
    assert get_response.status_code == 404