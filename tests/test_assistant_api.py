import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.api.main import create_app
from backend.assistant.provider import OpenAICompatibleClient, ProviderError
from backend.assistant.service import AssistantService
from backend.assistant.store import KnowledgeStore


def _store(tmp_path: Path) -> KnowledgeStore:
    source = tmp_path / "docs/contracts/README.md"
    source.parent.mkdir(parents=True)
    source.write_text(
        "# 健康估计接口\n\nSOC保守下界与容量保守下界共同决定可用能量下界。缺少RUL时必须保留原因码。",
        encoding="utf-8",
    )
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3", tmp_path)
    store.ensure_index()
    return store


class _Provider:
    model = "deepseek-chat"

    def __init__(self, answer="应优先依据SOC保守下界判断能量安全边界。", error=None):
        self.answer = answer
        self.error = error
        self.calls = 0

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        self.calls += 1
        assert "不得补写实验数字" in system_prompt
        assert "SOC保守下界" in user_prompt
        if self.error:
            raise self.error
        return self.answer


def test_assistant_api_calls_provider_and_binds_server_citations(tmp_path):
    provider = _Provider()
    service = AssistantService(_store(tmp_path), provider=provider)
    with TestClient(create_app(tmp_path / "runs", assistant_service=service)) as client:
        status = client.get("/assistant/status").json()
        assert status["mode"] == "model_api"
        assert status["provider_configured"] is True
        assert status["model"] == "deepseek-chat"

        response = client.post("/assistant/chat", json={"question": "SOC保守下界如何影响调度？"})

    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "model_api"
    assert body["answer"].startswith("应优先依据")
    assert body["citations"][0]["source_path"] == "docs/contracts/README.md"
    assert body["citations"][0]["chunk_id"] == body["retrieval"][0]["chunk_id"]
    assert body["retrieval_ms"] >= 0
    assert body["generation_ms"] >= 0
    assert provider.calls == 1


def test_assistant_api_uses_honest_local_evidence_mode_without_provider(tmp_path):
    service = AssistantService(_store(tmp_path), provider=None)
    with TestClient(create_app(tmp_path / "runs", assistant_service=service)) as client:
        response = client.post("/assistant/chat", json={"question": "RUL缺失时如何处理？"})
        knowledge = client.get("/assistant/knowledge")

    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "local_evidence"
    assert "本地证据" in body["answer"]
    assert body["degraded_reason"] == "MODEL_API_NOT_CONFIGURED"
    assert knowledge.status_code == 200
    assert knowledge.json()["collections"][0]["documents"] == 1
    assert knowledge.json()["recent_retrievals"]


def test_assistant_api_refuses_unretrieved_question_and_does_not_call_provider(tmp_path):
    provider = _Provider()
    service = AssistantService(_store(tmp_path), provider=provider)
    with TestClient(create_app(tmp_path / "runs", assistant_service=service)) as client:
        response = client.post("/assistant/chat", json={"question": "月球土壤样本的化学成分是什么？"})

    assert response.status_code == 200
    assert response.json()["mode"] == "refused"
    assert response.json()["citations"] == []
    assert provider.calls == 0


def test_assistant_api_falls_back_to_retrieved_evidence_on_provider_error(tmp_path):
    provider = _Provider(error=ProviderError("PROVIDER_TIMEOUT"))
    service = AssistantService(_store(tmp_path), provider=provider)
    with TestClient(create_app(tmp_path / "runs", assistant_service=service)) as client:
        response = client.post("/assistant/chat", json={"question": "SOC保守下界如何影响调度？"})

    body = response.json()
    assert response.status_code == 200
    assert body["mode"] == "local_evidence"
    assert body["degraded_reason"] == "PROVIDER_TIMEOUT"
    assert body["citations"]


def test_assistant_api_rejects_empty_and_oversized_questions(tmp_path):
    service = AssistantService(_store(tmp_path), provider=None)
    with TestClient(create_app(tmp_path / "runs", assistant_service=service)) as client:
        assert client.post("/assistant/chat", json={"question": "   "}).status_code == 422
        assert client.post("/assistant/chat", json={"question": "问" * 1_001}).status_code == 422


class _HttpResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


def test_openai_compatible_client_keeps_key_in_authorization_header_only():
    captured = {}

    def opener(request, timeout):
        captured["authorization"] = request.get_header("Authorization")
        captured["url"] = request.full_url
        captured["body"] = json.loads(request.data)
        captured["timeout"] = timeout
        return _HttpResponse({"choices": [{"message": {"content": "有依据的回答"}}]})

    client = OpenAICompatibleClient(
        base_url="https://api.example.test",
        api_key="secret-test-key",
        model="deepseek-chat",
        timeout_s=12,
        opener=opener,
    )
    answer = client.complete("系统约束", "用户问题")

    assert answer == "有依据的回答"
    assert captured == {
        "authorization": "Bearer secret-test-key",
        "url": "https://api.example.test/chat/completions",
        "body": {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": "系统约束"},
                {"role": "user", "content": "用户问题"},
            ],
            "temperature": 0.2,
            "max_tokens": 900,
        },
        "timeout": 12,
    }
