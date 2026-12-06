import pytest
from fastapi.testclient import TestClient

from agentloom.web.app import create_app

pytest.importorskip("fastapi")


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app())


def test_index_serves_polished_ui(client: TestClient) -> None:
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "灵织 AgentLoom" in res.text
    assert "事件轨迹" in res.text
    assert "/api/run" in res.text


def test_healthz_and_meta(client: TestClient) -> None:
    health = client.get("/healthz")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    meta = client.get("/api/meta")
    assert meta.status_code == 200
    data = meta.json()
    assert data["name"] == "AgentLoom"
    assert data["components"]["planners"] == ["simple"]
    assert data["components"]["models"] == ["echo"]


def test_run_endpoint_returns_reply_trace_and_history(client: TestClient) -> None:
    res = client.post("/api/run", json={"goal": "ship the feature"})
    assert res.status_code == 200
    data = res.json()
    assert "Take action" in data["reply"]
    assert data["run_id"]
    assert [e["type"] for e in data["events"]] == ["run_started", "run_completed"]
    assert [m["content"] for m in data["history"]][-2:] == [
        "ship the feature",
        data["reply"],
    ]


def test_plan_endpoint_returns_steps(client: TestClient) -> None:
    res = client.post("/api/plan", json={"goal": "ship it"})
    assert res.status_code == 200
    data = res.json()
    assert data["goal"] == "ship it"
    assert [s["title"] for s in data["steps"]] == [
        "Understand the goal",
        "Take action",
        "Review the result",
    ]
    assert data["steps"][0]["depends_on"] == []
    assert data["steps"][1]["depends_on"] == [data["steps"][0]["step_id"]]


def test_echo_endpoint(client: TestClient) -> None:
    res = client.post("/api/echo", json={"text": "hello loom"})
    assert res.status_code == 200
    assert res.json() == {"reply": "Echo: hello loom", "name": "echo"}


def test_blank_inputs_rejected(client: TestClient) -> None:
    assert client.post("/api/run", json={"goal": "   "}).status_code == 422
    assert client.post("/api/plan", json={"goal": ""}).status_code == 422
    assert client.post("/api/echo", json={"text": " "}).status_code == 422
    assert client.post("/api/run", json={"goal": "x", "extra": 1}).status_code == 422


def test_unknown_route_json_404(client: TestClient) -> None:
    res = client.get("/no-such-page")
    assert res.status_code == 404
    assert res.json() == {"detail": "not found"}
