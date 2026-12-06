"""AgentLoom command-line interface."""

from __future__ import annotations

import asyncio

import typer

from agentloom import __version__
from agentloom.agents.simple import SimpleAgent, SimplePlanner
from agentloom.memory.in_memory import InMemoryMemory
from agentloom.models.echo import EchoModel
from agentloom.registry.registry import PlannerRegistry, ToolRegistry

app = typer.Typer(
    name="agentloom",
    help="AgentLoom (灵织) — build, compose, run, observe and evaluate agents.",
    no_args_is_help=True,
)


def _default_registries() -> tuple[ToolRegistry, PlannerRegistry]:
    """Registries pre-populated with the built-in deterministic components."""
    tools = ToolRegistry()
    planners = PlannerRegistry()
    planners.register_factory("simple", SimplePlanner)
    return tools, planners


@app.callback(invoke_without_command=True)
def _main(
    version: bool = typer.Option(
        False, "--version", "-V", help="Show the AgentLoom version and exit."
    ),
) -> None:
    if version:
        typer.echo(f"agentloom {__version__}")
        raise typer.Exit()


@app.command("run")
def run_command(
    goal: str = typer.Argument(..., help="Goal / user input for the built-in simple agent."),
    trace: bool = typer.Option(False, "--trace", help="Also print the JSON-Lines event trace."),
) -> None:
    """Run the built-in SimpleAgent once and print its reply."""
    from agentloom.runners.local import LocalRunner

    async def _run() -> None:
        agent = SimpleAgent(memory=InMemoryMemory())
        reply, run_trace = await LocalRunner(agent).run(goal)
        typer.echo(reply.content)
        if trace:
            typer.echo(run_trace.to_json_lines(), err=True)

    try:
        asyncio.run(_run())
    except ValueError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=2) from exc


@app.command("plan")
def plan_command(
    goal: str = typer.Argument(..., help="Goal to plan with the built-in simple planner."),
) -> None:
    """Print the steps of a plan for GOAL as JSON (one object)."""
    import json

    async def _plan() -> None:
        plan = await SimplePlanner().plan(goal, [])
        typer.echo(
            json.dumps(
                {
                    "goal": plan.goal,
                    "steps": [
                        {
                            "step_id": str(step.step_id),
                            "title": step.title,
                            "description": step.description,
                            "depends_on": [str(dep) for dep in step.depends_on],
                        }
                        for step in plan.steps
                    ],
                },
                ensure_ascii=False,
            )
        )

    try:
        asyncio.run(_plan())
    except ValueError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=2) from exc


@app.command("components")
def components_command() -> None:
    """List built-in component names available in the default registries."""
    tools, planners = _default_registries()
    typer.echo(f"tools: {', '.join(tools.names()) or '(none built-in yet)'}")
    typer.echo(f"planners: {', '.join(planners.names()) or '(none)'}")
    typer.echo("models: echo")
    typer.echo("memory: in-memory (agentloom.memory.InMemoryMemory)")


@app.command("web")
def web_command(
    host: str = typer.Option("127.0.0.1", "--host", help="Bind host for the web UI."),
    port: int = typer.Option(8000, "--port", help="Bind port for the web UI."),
    reload: bool = typer.Option(False, "--reload", help="Enable uvicorn auto-reload (dev)."),
) -> None:
    """Start the graphical web console (requires the `server` extra)."""
    try:
        from agentloom.web.app import run_server
    except ImportError as exc:
        typer.echo(
            "error: web UI needs the server extra — run: uv sync --extra server",
            err=True,
        )
        raise typer.Exit(code=2) from exc
    typer.echo(f"AgentLoom web UI running at http://{host}:{port} (Ctrl+C to stop)")
    run_server(host=host, port=port, reload=reload)


@app.command("echo")
def echo_command(
    text: str = typer.Argument(..., help="Text to echo through the built-in EchoModel."),
) -> None:
    """Run the deterministic EchoModel once and print its reply."""
    from agentloom.core.messages import Message, MessageRole

    async def _echo() -> None:
        reply = await EchoModel().complete(
            [Message(role=MessageRole.USER, content=text)]
        )
        typer.echo(reply.content)

    try:
        asyncio.run(_echo())
    except ValueError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=2) from exc


def main() -> None:
    """Console-script entry point."""
    app()
