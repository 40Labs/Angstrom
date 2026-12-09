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


def test_modes_activity_power_are_independent_and_finish_restores():
    with TestClient(create_app()) as client:
        def command(tool, **arguments):
            return client.post("/api/commands", json={"tool": tool, "arguments": arguments})
        assert command("display.set_mode", mode="ambient").status_code == 200
        assert command("display.set_mode", mode="assistant").json()["return_mode"] == "ambient"
        assert command("assistant.demo_transition", state="thinking").status_code == 409
        assert command("assistant.demo_transition", state="listening").json()["assistant_state"] == "listening"
        assert command("assistant.demo_transition", state="thinking").status_code == 200
        result = command("display.set_power", power="standby").json()
        assert result["display_mode"] == "assistant"
        assert result["assistant_state"] == "thinking"
        assert result["display_power"] == "standby"
        assert command("assistant.demo_transition", state="speaking").status_code == 200
        result = command("assistant.finish").json()
        assert result["display_mode"] == "ambient"
        assert result["assistant_state"] == "idle"
        assert result["display_power"] == "standby"
        assert command("assistant.finish").json()["revision"] == result["revision"]
        assert command("display.set_power", power="unknown").status_code == 422
        assert command("display.set_power", power="on").json()["display_mode"] == "ambient"


def test_invalid_transition_does_not_publish():
    core = Core()
    with TestClient(create_app(core)) as client:
        result = client.post("/api/commands", json={
            "tool": "assistant.demo_transition", "arguments": {"state": "speaking"}
        })
        assert result.status_code == 409
        assert core.state.revision == 0
        assert core.state.assistant_state == "idle"
