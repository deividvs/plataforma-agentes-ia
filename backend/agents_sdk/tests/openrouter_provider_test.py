"""OpenRouter routing: model ids, run config selection and knowledge fallback."""

from types import SimpleNamespace

import pytest

from backend.agents_sdk.tests.agent_workforce_config_test import _agent_payload
from backend.services import ai_provider_service as service
from backend.services.flow_agent_workforce_runner import (
    _compile_workforce_agents,
    _format_knowledge_search_results,
)

KNOWLEDGE_SETTINGS = {
    "agent_context": {
        "knowledge": {
            "file_search": {
                "enabled": True,
                "vector_store_id": "vs_test",
                "max_num_results": 2,
            },
            "web_search": {"enabled": True},
        }
    }
}


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        ("gpt-5.6-sol", "openai/gpt-5.6-sol"),
        (" gpt-4o-mini ", "openai/gpt-4o-mini"),
        ("anthropic/claude-x", "anthropic/claude-x"),
        (None, "openai/gpt-4o-mini"),
    ],
)
def test_openrouter_model_id(model, expected):
    assert service.openrouter_model_id(model) == expected


def test_openrouter_provider_prefixes_model_and_uses_openrouter_url():
    provider = service.OpenRouterModelProvider(api_key="sk-or-test")
    model = provider.get_model("gpt-5.6-sol")

    assert model.model == "openai/gpt-5.6-sol"
    assert "openrouter.ai" in str(model._client.base_url)


def test_run_config_prefers_openrouter_key(monkeypatch):
    monkeypatch.setattr(service, "get_company_openrouter_api_key", lambda db, cid: "sk-or-test")
    monkeypatch.setattr(
        service,
        "get_company_openai_api_key",
        lambda db, cid: pytest.fail("OpenAI key must not be used for the run"),
    )

    run_config = service.build_company_openai_run_config(None, 1, model_override=None)

    assert service.run_config_uses_openrouter(run_config)


def test_run_config_falls_back_to_openai_without_openrouter_key(monkeypatch):
    monkeypatch.setattr(service, "get_company_openrouter_api_key", lambda db, cid: None)
    monkeypatch.setattr(service, "get_company_openai_api_key", lambda db, cid: "sk-test")

    run_config = service.build_company_openai_run_config(None, 1, model_override=None)

    assert not service.run_config_uses_openrouter(run_config)


def test_compile_without_hosted_tools_swaps_file_search_for_function_tool():
    compiled = _compile_workforce_agents(
        agent_configs={"coordenador": _agent_payload("coordenador")},
        root_agent_key="coordenador",
        workforce_settings=KNOWLEDGE_SETTINGS,
        hosted_tools_supported=False,
        knowledge_api_key="sk-test",
    )

    tool_names = [getattr(tool, "name", "") for tool in compiled.root_agent.tools]

    assert "consultar_base_de_conhecimento" in tool_names
    assert "file_search" not in tool_names
    assert "web_search" not in tool_names
    assert any("web_search: skipped" in warning for warning in compiled.warnings)


def test_compile_without_hosted_tools_and_openai_key_skips_knowledge():
    compiled = _compile_workforce_agents(
        agent_configs={"coordenador": _agent_payload("coordenador")},
        root_agent_key="coordenador",
        workforce_settings=KNOWLEDGE_SETTINGS,
        hosted_tools_supported=False,
        knowledge_api_key=None,
    )

    tool_names = [getattr(tool, "name", "") for tool in compiled.root_agent.tools]

    assert "consultar_base_de_conhecimento" not in tool_names
    assert "file_search" not in tool_names
    assert any("file_search: skipped" in warning for warning in compiled.warnings)


def test_format_knowledge_search_results():
    results = SimpleNamespace(
        data=[
            SimpleNamespace(
                filename="base.md",
                content=[SimpleNamespace(type="text", text="Código BASE-TESTE-123")],
            )
        ]
    )

    assert _format_knowledge_search_results(results) == "[base.md]\nCódigo BASE-TESTE-123"
    assert "Nenhum trecho" in _format_knowledge_search_results(SimpleNamespace(data=[]))
