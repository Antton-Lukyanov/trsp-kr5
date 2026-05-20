def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}

def test_no_x_user_id_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401

def test_regular_user_cannot_access_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403

def test_admin_can_access_stats(client):
    client.post("/tasks/", json={"title": "Task1", "status": "todo", "priority": 3}, headers={"X-User-Id": "10", "X-User-Role": "admin"})
    client.post("/tasks/", json={"title": "Task2", "status": "done", "priority": 4}, headers={"X-User-Id": "10", "X-User-Role": "admin"})
    
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "admin"})
    assert response.status_code == 200
    assert response.json()["total_tasks"] == 2
    assert response.json()["by_status"]["todo"] == 1
    assert response.json()["by_status"]["done"] == 1

def test_regular_user_cannot_delete_foreign_task(client):
    client.post("/tasks/", json={"title": "User10 task", "status": "todo", "priority": 3}, headers={"X-User-Id": "10", "X-User-Role": "user"})
    
    response = client.delete("/tasks/1", headers={"X-User-Id": "20", "X-User-Role": "user"})
    assert response.status_code == 404

def test_admin_can_delete_any_task(client):
    client.post("/tasks/", json={"title": "User10 task", "status": "todo", "priority": 3}, headers={"X-User-Id": "10", "X-User-Role": "user"})
    
    response = client.delete("/admin/tasks/1", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert response.status_code == 200
    
    get_response = client.get("/tasks/1", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert get_response.status_code == 404

def test_swagger_tags_present(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    tags = [tag["name"] for tag in response.json()["tags"]]
    assert "tasks" in tags
    assert "users" in tags
    assert "admin" in tags