"""Development-only HTTP/WebSocket interface. No real device or private data."""
import asyncio
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from .contracts import Command, Snapshot
from .core import Core, UnknownTool, InvalidTransition


def create_app(core: Core | None = None) -> FastAPI:
    core = core if core is not None else Core()
    app = FastAPI(title="Angstrom Core", version="0.1.0-dev")

    @app.get("/api/health")
    async def health():
        return {"status": "ok", "mode": "development", "hardware": "simulated"}

    @app.get("/api/state", response_model=Snapshot)
    async def state():
        return core.state

    @app.post("/api/commands", response_model=Snapshot)
    async def command(request: Command):
        try:
            return core.execute(request.tool, request.arguments)
        except UnknownTool:
            raise HTTPException(status_code=404, detail="Unknown or unavailable tool")
        except InvalidTransition as exc:
            raise HTTPException(status_code=409, detail=str(exc))
        except ValidationError:
            raise HTTPException(status_code=422, detail="Invalid tool arguments")

    @app.websocket("/ws/state")
    async def updates(ws: WebSocket):
        await ws.accept()
        q = core.subscribe()
        async def send():
            while True:
                await ws.send_json((await q.get()).model_dump())
        async def receive():
            while True:
                if (await ws.receive())["type"] == "websocket.disconnect":
                    return
        try:
            sender = asyncio.create_task(send())
            receiver = asyncio.create_task(receive())
            try:
                await asyncio.wait({sender, receiver}, return_when=asyncio.FIRST_COMPLETED)
            finally:
                sender.cancel()
                receiver.cancel()
                await asyncio.gather(sender, receiver, return_exceptions=True)
        finally:
            core.unsubscribe(q)

    # Optional locally built UI. Register after API routes.
    dist = os.environ.get("ANGSTROM_UI_DIST")
    if dist:
        app.mount("/", StaticFiles(directory=Path(dist), html=True), name="dashboard")
    return app


app = create_app()
