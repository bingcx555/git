"""AgentLoom command-line interface."""

from __future__ import annotations

import typer

from agentloom import __version__

app = typer.Typer(
    name="agentloom",
    help="AgentLoom (灵织) — build, compose, run, observe and evaluate agents.",
    no_args_is_help=True,
)


@app.callback(invoke_without_command=True)
def _main(
    version: bool = typer.Option(
        False, "--version", "-V", help="Show the AgentLoom version and exit."
    ),
) -> None:
    if version:
        typer.echo(f"agentloom {__version__}")
        raise typer.Exit()


def main() -> None:
    """Console-script entry point."""
    app()
