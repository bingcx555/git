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
