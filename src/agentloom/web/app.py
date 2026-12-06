"""FastAPI web runner and single-page console for AgentLoom.

The web layer is intentionally thin: it reuses the deterministic
``SimpleAgent`` / ``SimplePlanner`` / ``EchoModel`` and ``LocalRunner``
traces. Provider-backed adapters can replace those later without changing
the HTTP contract. Install with the ``server`` extra::

    uv sync --extra server
    uv run agentloom web --host 127.0.0.1 --port 8000
"""

from __future__ import annotations

import json
from importlib import resources
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, field_validator

from agentloom import __version__
from agentloom.agents.simple import SimpleAgent, SimplePlanner
from agentloom.core.messages import Message, MessageRole
from agentloom.memory.in_memory import InMemoryMemory
from agentloom.models.echo import EchoModel
from agentloom.runners.local import LocalRunner


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RunRequest(_StrictModel):
    goal: str

    @field_validator("goal")
    @classmethod
    def _goal_not_blank(cls, value: str) -> str:
        clean = value.strip()
        if not clean:
            raise ValueError("goal must not be blank")
        return clean


class PlanRequest(_StrictModel):
    goal: str

    @field_validator("goal")
    @classmethod
    def _goal_not_blank(cls, value: str) -> str:
        clean = value.strip()
        if not clean:
            raise ValueError("goal must not be blank")
        return clean


class EchoRequest(_StrictModel):
    text: str

    @field_validator("text")
    @classmethod
    def _text_not_blank(cls, value: str) -> str:
        clean = value.strip()
        if not clean:
            raise ValueError("text must not be blank")
        return clean


def _index_html() -> str:
    """Load the packaged single-page UI (falls back to a tiny inline page)."""
    try:
        return (
            resources.files("agentloom.web")
            .joinpath("static/index.html")
            .read_text(encoding="utf-8")
        )
    except Exception:
        return (
            "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
            "<title>灵织 AgentLoom</title></head><body>"
            "<h1>灵织 AgentLoom</h1><p>UI 资源缺失，请检查安装。</p>"
            "</body></html>"
        )


def create_app() -> FastAPI:
    """Build the FastAPI application (factory keeps tests independent)."""
    app = FastAPI(
        title="AgentLoom Web",
        version=__version__,
        description="灵织 AgentLoom 图形控制台：运行 Agent、查看计划与事件轨迹。",
    )

    # One in-memory session per app instance; intentionally ephemeral.
    memory = InMemoryMemory()
    agent = SimpleAgent(memory=memory)
    runner = LocalRunner(agent)
    planner = SimplePlanner()
    model = EchoModel()

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def index() -> HTMLResponse:
        return HTMLResponse(content=_index_html())

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.get("/api/meta")
    async def meta() -> dict[str, Any]:
        return {
            "name": "AgentLoom",
            "zh_name": "灵织",
            "version": __version__,
            "components": {
                "tools": [],
                "planners": ["simple"],
                "models": ["echo"],
                "memory": "in-memory",
                "runner": "local",
            },
        }

    @app.post("/api/run")
    async def run_agent(payload: RunRequest) -> JSONResponse:
        try:
            reply, trace = await runner.run(payload.goal)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        history = await memory.load()
        return JSONResponse(
            content={
                "reply": reply.content,
                "name": reply.name,
                "role": reply.role.value,
                "run_id": str(trace.run_id),
                "events": [json.loads(e.model_dump_json()) for e in trace.events],
                "history": [m.model_dump(mode="json") for m in history],
            }
        )

    @app.post("/api/plan")
    async def plan(payload: PlanRequest) -> JSONResponse:
        try:
            result = await planner.plan(payload.goal, [])
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return JSONResponse(
            content={
                "goal": result.goal,
                "plan_id": str(result.plan_id),
                "steps": [
                    {
                        "step_id": str(step.step_id),
                        "title": step.title,
                        "description": step.description,
                        "depends_on": [str(dep) for dep in step.depends_on],
                    }
                    for step in result.steps
                ],
            }
        )

    @app.post("/api/echo")
    async def echo(payload: EchoRequest) -> JSONResponse:
        try:
            reply = await model.complete(
                [Message(role=MessageRole.USER, content=payload.text)]
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return JSONResponse(content={"reply": reply.content, "name": reply.name})

    @app.exception_handler(404)
    async def _not_found(_request: Request, _exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": "not found"})

    return app


def run_server(host: str = "127.0.0.1", port: int = 8000, reload: bool = False) -> None:
    """Start the web UI with uvicorn (server extra)."""
    import uvicorn

    uvicorn.run(
        "agentloom.web.app:create_app",
        factory=True,
        host=host,
        port=port,
        reload=reload,
    )


# Convenient module-level app for `uvicorn agentloom.web.app:app`.
app = create_app()

__all__ = ["app", "create_app", "run_server"]

