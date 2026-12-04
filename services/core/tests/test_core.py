from fastapi.testclient import TestClient
from angstrom.core import Core
from angstrom.main import create_app


def test_native_command_is_validated_and_idempotent():
    core = Core()
    with TestClient(create_app(core)) as client:
        assert client.get("/api/health").json()["hardware"] == "simulated"
        assert client.get("/api/state").json()["revision"] == 0
        command = {"tool": "display.set_mode", "arguments": {"mode": "ambient"}}
        assert client.post("/api/commands", json=command).json()["revision"] == 1
        assert client.post("/api/commands", json=command).json()["revision"] == 1
        assert core.display.mode == "ambient"
        assert client.post("/api/commands", json={
            "tool": "display.set_mode", "arguments": {"mode": "bad"}
        }).status_code == 422
        assert client.post("/api/commands", json={
            "tool": "display.set_mode", "arguments": {"mode": "dashboard", "extra": 1}
        }).status_code == 422
        assert client.post("/api/commands", json={
            "tool": "shell.run", "arguments": {}
        }).status_code == 404
        assert client.get("/api/state").json()["revision"] == 1


def test_websocket_initial_snapshot_and_update():
    with TestClient(create_app()) as client:
        with client.websocket_connect("/ws/state") as ws:
            assert ws.receive_json()["revision"] == 0
            result = client.post("/api/commands", json={
                "tool": "display.set_mode", "arguments": {"mode": "assistant"}
            })
            assert result.status_code == 200
            assert ws.receive_json()["display_mode"] == "assistant"
        with client.websocket_connect("/ws/state") as ws:
            assert ws.receive_json()["revision"] == 1
