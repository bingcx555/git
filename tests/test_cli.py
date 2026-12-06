import json

from typer.testing import CliRunner

from agentloom import __version__
from agentloom.cli import app

runner = CliRunner()


def test_cli_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_cli_help_shows_when_no_args() -> None:
    result = runner.invoke(app, [])
    assert result.exit_code == 0 or result.exit_code == 2
    assert "AgentLoom" in result.output


def test_cli_run_prints_reply() -> None:
    result = runner.invoke(app, ["run", "ship the feature"])
    assert result.exit_code == 0
    assert "Understand the goal" in result.output


def test_cli_run_with_trace() -> None:
    result = runner.invoke(app, ["run", "ship it", "--trace"])
    assert result.exit_code == 0
    # Trace goes to stderr in real terminals; CliRunner mixes by default.
    assert "run_started" in result.output
    assert "run_completed" in result.output


def test_cli_plan_outputs_json() -> None:
    result = runner.invoke(app, ["plan", "ship it"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["goal"] == "ship it"
    assert [s["title"] for s in data["steps"]] == [
        "Understand the goal",
        "Take action",
        "Review the result",
    ]


def test_cli_components_lists_builtins() -> None:
    result = runner.invoke(app, ["components"])
    assert result.exit_code == 0
    assert "simple" in result.output
    assert "echo" in result.output


def test_cli_echo_prints_reply() -> None:
    result = runner.invoke(app, ["echo", "hello loom"])
    assert result.exit_code == 0
    assert result.output.strip() == "Echo: hello loom"


def test_cli_web_help_lists_options() -> None:
    result = runner.invoke(app, ["web", "--help"])
    assert result.exit_code == 0
    assert "--host" in result.output
    assert "--port" in result.output
