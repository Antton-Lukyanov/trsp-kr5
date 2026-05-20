import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_connect_with_valid_username():
    client = TestClient(app)
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        data = websocket.receive_json()
        assert data["type"] == "system"
        assert "alice joined" in data["message"]

def test_connect_without_username():
    client = TestClient(app)
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python") as websocket:
            pass

def test_send_and_receive_message():
    client = TestClient(app)
    with client.websocket_connect("/ws/rooms/test?username=alice") as websocket:
        websocket.receive_json()  # system message
        
        websocket.send_json({"type": "message", "text": "Hello"})
        response = websocket.receive_json()
        
        assert response["type"] == "message"
        assert response["username"] == "alice"
        assert response["text"] == "Hello"

def test_two_clients_same_room():
    client = TestClient(app)
    
    with client.websocket_connect("/ws/rooms/same?username=alice") as ws1:
        ws1.receive_json()  # alice joined
        
        with client.websocket_connect("/ws/rooms/same?username=bob") as ws2:
            ws2.receive_json()  # bob joined
            
            ws1.send_json({"type": "message", "text": "Hello from Alice"})
            
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()
            
            assert msg1["text"] == "Hello from Alice"
            assert msg2["text"] == "Hello from Alice"

def test_different_rooms_isolated():
    client = TestClient(app)
    
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json()
        
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()
            
            ws1.send_json({"type": "message", "text": "Secret"})
            
            msg1 = ws1.receive_json()
            
            with pytest.raises(Exception):
                ws2.receive_json(timeout=1)

def test_message_too_long():
    client = TestClient(app)
    
    with client.websocket_connect("/ws/rooms/long?username=alice") as websocket:
        websocket.receive_json()
        
        long_text = "x" * 301
        websocket.send_json({"type": "message", "text": long_text})
        
        error = websocket.receive_json()
        assert error["type"] == "error"
        assert "too long" in error["detail"]

def test_user_removed_after_disconnect():
    client = TestClient(app)
    
    with client.websocket_connect("/ws/rooms/clean?username=alice") as websocket:
        websocket.receive_json()
        
        response = client.get("/rooms/clean/users")
        assert response.json()["users"] == ["alice"]
    
    response = client.get("/rooms/clean/users")
    assert response.json()["users"] == []ы