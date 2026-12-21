import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

import src.ai.groq_agent as agent
from src.ai.groq_agent import AIServiceError, answer_question
from src.ai.tools import build_tool_context


def _response(message):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=message)]
    )


class FakeCompletions:
    def __init__(self, responses=None, error=None):
        self.responses = list(responses or [])
        self.error = error
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error is not None:
            raise self.error
        if not self.responses:
            raise AssertionError("Unexpected Groq API call")
        return self.responses.pop(0)


class FakeClient:
    def __init__(self, responses=None, error=None):
        self.completions = FakeCompletions(responses, error)
        self.chat = SimpleNamespace(
            completions=self.completions
        )


@pytest.fixture
def tool_context(forecast_data):
    return build_tool_context(forecast_data)


def test_response_without_tool_calls_returns_final_answer(tool_context):
    client = FakeClient(
        [_response({"content": "The forecast is 110 units."})]
    )

    answer = answer_question(
        "What is the forecast total?",
        context=tool_context,
        client=client,
    )

    assert answer == "The forecast is 110 units."
    assert len(client.completions.calls) == 1
    assert client.completions.calls[0]["tools"]
    assert (
        client.completions.calls[0]["max_completion_tokens"]
        == agent.MAX_COMPLETION_TOKENS
    )


def test_gpt_oss_reasoning_is_hidden_and_final_text_is_returned(
    tool_context,
):
    client = FakeClient(
        [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message={
                            "content": None,
                            "reasoning": "private reasoning",
                            "tool_calls": [
                                {
                                    "id": "call-1",
                                    "function": {
                                        "name": "get_validation_metrics",
                                        "arguments": "{}",
                                    },
                                }
                            ],
                        }
                    )
                ],
                usage=SimpleNamespace(
                    completion_tokens_details=SimpleNamespace(
                        reasoning_tokens=2400
                    )
                ),
            ),
            _response(
                {
                    "content": "Historical holdout WAPE was 14.15%.",
                    "reasoning": "more private reasoning",
                }
            ),
        ]
    )

    answer = answer_question(
        "What is the historical WAPE?",
        context=tool_context,
        client=client,
        model="openai/gpt-oss-120b",
    )

    assert answer == "Historical holdout WAPE was 14.15%."
    assert "private reasoning" not in answer
    for call in client.completions.calls:
        assert call["max_completion_tokens"] == 16_384
        assert call["reasoning_format"] == "hidden"
    assistant_message = client.completions.calls[1]["messages"][2]
    assert "reasoning" not in assistant_message


def test_agent_executes_registered_tool_and_returns_evidence_answer(
    tool_context,
):
    call = {
        "id": "call-1",
        "type": "function",
        "function": {
            "name": "get_forecast_summary",
            "arguments": "{}",
        },
    }
    client = FakeClient(
        [
            _response(
                {
                    "content": None,
                    "tool_calls": [call],
                }
            ),
            _response(
                {"content": "The filtered forecast total is 110 units."}
            ),
        ]
    )

    answer = answer_question(
        "What is forecasted?",
        context=tool_context,
        client=client,
    )

    assert "110 units" in answer
    tool_message = client.completions.calls[1]["messages"][-1]
    result = json.loads(tool_message["content"])
    assert result["total_predicted_sales"] == 110.0
    assert len(client.completions.calls) == 2
    assert all(
        call["max_completion_tokens"] == agent.MAX_COMPLETION_TOKENS
        for call in client.completions.calls
    )


def test_empty_final_answer_after_token_limit_has_useful_message(
    tool_context,
):
    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message={"content": None, "reasoning": "internal only"},
                finish_reason="length",
            )
        ]
    )
    client = FakeClient([response])

    with pytest.raises(AIServiceError, match="token limit") as raised:
        answer_question(
            "Question",
            context=tool_context,
            client=client,
            model="openai/gpt-oss-120b",
        )

    assert "more focused question" in str(raised.value)
    assert "internal only" not in str(raised.value)


def test_unknown_tool_is_not_executed_and_receives_safe_error(
    tool_context,
):
    call = {
        "id": "call-unknown",
        "function": {
            "name": "execute_python",
            "arguments": "{}",
        },
    }
    client = FakeClient(
        [
            _response({"content": None, "tool_calls": [call]}),
            _response({"content": "That tool is unavailable."}),
        ]
    )

    answer = answer_question(
        "Do something",
        context=tool_context,
        client=client,
    )

    assert answer == "That tool is unavailable."
    assert "not registered" in client.completions.calls[1]["messages"][-1][
        "content"
    ]


def test_malformed_arguments_are_reported_without_execution(
    tool_context,
):
    call = {
        "id": "call-malformed",
        "function": {
            "name": "get_forecast_summary",
            "arguments": "{not-json",
        },
    }
    client = FakeClient(
        [
            _response({"content": None, "tool_calls": [call]}),
            _response({"content": "I could not read those arguments."}),
        ]
    )

    answer = answer_question(
        "Question",
        context=tool_context,
        client=client,
    )

    assert answer == "I could not read those arguments."
    assert "malformed JSON" in client.completions.calls[1]["messages"][-1][
        "content"
    ]


def test_agent_never_executes_more_than_five_tools(
    tool_context,
    monkeypatch,
):
    executions = []
    monkeypatch.setattr(
        agent,
        "execute_tool",
        lambda *args: executions.append(args) or {"ok": True},
    )
    calls = [
        {
            "id": f"call-{index}",
            "function": {
                "name": "get_validation_metrics",
                "arguments": "{}",
            },
        }
        for index in range(6)
    ]
    client = FakeClient(
        [_response({"content": None, "tool_calls": calls})]
    )

    answer = answer_question(
        "Give me data",
        context=tool_context,
        client=client,
    )

    assert len(executions) == 5
    assert "five data lookups" in answer
    assert len(client.completions.calls) == 1


def test_missing_api_key_is_handled_without_sdk_call(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(agent, "load_dotenv", lambda: False)

    with pytest.raises(AIServiceError, match="GROQ_API_KEY"):
        answer_question("Hello")


def test_missing_sdk_is_reported_without_installing_or_network_access(
    tool_context,
    monkeypatch,
):
    monkeypatch.setenv("GROQ_API_KEY", "test-only-placeholder")
    monkeypatch.setattr(agent, "load_dotenv", lambda: False)
    monkeypatch.setitem(sys.modules, "groq", None)

    with pytest.raises(AIServiceError, match="Groq SDK is unavailable"):
        answer_question(
            "Question",
            context=tool_context,
        )


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (
            type("AuthenticationError", (Exception,), {"status_code": 401})(
                "do not show this detail"
            ),
            "Check GROQ_API_KEY",
        ),
        (
            type("RateLimitError", (Exception,), {"status_code": 429})(),
            "(?i)rate limit or quota",
        ),
        (
            type("PaymentRequiredError", (Exception,), {"status_code": 402})(),
            "access or quota",
        ),
        (
            type("PermissionDeniedError", (Exception,), {"status_code": 403})(),
            "access or quota",
        ),
        (
            type("NotFoundError", (Exception,), {"status_code": 404})(),
            "model is unavailable",
        ),
        (
            type("InternalServerError", (Exception,), {"status_code": 503})(),
            "temporarily unavailable",
        ),
        (TimeoutError("secret or detail"), "timed out"),
        (
            type("APIConnectionError", (Exception,), {})("private network"),
            "Could not connect",
        ),
    ],
)
def test_groq_api_errors_are_sanitized(
    tool_context,
    error,
    message,
):
    client = FakeClient(error=error)

    with pytest.raises(AIServiceError, match=message) as raised:
        answer_question(
            "Question",
            context=tool_context,
            client=client,
        )

    assert "private network" not in str(raised.value)
    assert "do not show" not in str(raised.value)


@pytest.mark.parametrize(
    "response",
    [
        SimpleNamespace(choices=[]),
        _response({"content": None}),
        SimpleNamespace(choices=[SimpleNamespace(message=None)]),
    ],
)
def test_invalid_or_empty_model_responses_are_handled(
    tool_context,
    response,
):
    client = FakeClient([response])

    with pytest.raises(
        AIServiceError,
        match="Groq (returned|did not return)",
    ):
        answer_question(
            "Question",
            context=tool_context,
            client=client,
        )


def test_model_can_be_configured_with_environment_variable(
    tool_context,
    monkeypatch,
):
    monkeypatch.setenv("GROQ_MODEL", "configured-model-id")
    client = FakeClient([_response({"content": "Done."})])

    answer_question(
        "Question",
        context=tool_context,
        client=client,
    )

    assert client.completions.calls[0]["model"] == "configured-model-id"


def test_question_validation_is_bounded(tool_context):
    with pytest.raises(AIServiceError, match="4,000"):
        answer_question(
            "x" * 4001,
            context=tool_context,
            client=FakeClient(),
        )


def test_existing_dashboard_runs_without_groq_sdk(
    forecast_data,
    monkeypatch,
):
    from streamlit.testing.v1 import AppTest

    import src.data.forecast_loader as forecast_loader
    import src.data.family_mapping as family_mapping

    monkeypatch.setitem(sys.modules, "groq", None)
    monkeypatch.setattr(
        forecast_loader,
        "load_forecast_data",
        lambda: forecast_data.copy(),
    )
    monkeypatch.setattr(
        family_mapping,
        "load_family_mapping",
        lambda: pd.DataFrame(
            columns=["product_family_id", "family_name"]
        ),
    )

    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run(timeout=10)

    assert not app.exception
