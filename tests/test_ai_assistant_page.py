import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import src.ai.groq_agent as agent
import src.pages.ai_assistant as assistant_page


def _run_app(monkeypatch, forecast_data):
    import src.data.family_mapping as family_mapping
    import src.data.forecast_loader as forecast_loader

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
    return AppTest.from_file(str(app_path)).run(timeout=20)


def _select_ai_assistant(app):
    app.sidebar.radio[0].set_value("AI Assistant")
    return app.run(timeout=20)


def _submit_question(app, question):
    app.text_input(key="ai_assistant_question").set_value(question)
    app.button(key="ai_assistant_send").click()
    return app.run(timeout=20)


def _markdown_text(app):
    return "\n".join(str(element.value) for element in app.markdown)


def test_ai_assistant_renders_with_existing_dashboard_theme(
    forecast_data,
    monkeypatch,
):
    app = _select_ai_assistant(_run_app(monkeypatch, forecast_data))

    assert not app.exception
    assert "AI Assistant" in _markdown_text(app)
    assert any(
        "allowlisted, read-only data tools" in caption.value
        for caption in app.caption
    )
    assert any(
        "no narrowing dashboard filters are active" in caption.value
        and "all available data" in caption.value
        for caption in app.caption
    )
    assert app.text_input(key="ai_assistant_question")
    assert app.button(key="ai_assistant_send")
    assert app.button(key="ai_assistant_reset")


def test_ai_assistant_remains_accessible_for_an_empty_filter_scope(
    forecast_data,
    monkeypatch,
):
    app = _run_app(monkeypatch, forecast_data)
    app.session_state["applied_store"] = 999
    app = app.run(timeout=20)
    app = _select_ai_assistant(app)

    assert not app.exception
    assert "AI Assistant" in _markdown_text(app)


def test_submission_displays_and_persists_conversation_and_reset(
    forecast_data,
    monkeypatch,
):
    calls = []

    def fake_answer(question, context=None):
        calls.append((question, context))
        return "The filtered forecast total is 110 units."

    monkeypatch.setattr(assistant_page, "answer_question", fake_answer)
    app = _run_app(monkeypatch, forecast_data)
    app.session_state["applied_store"] = 1
    app.session_state["applied_family"] = "Beta"
    app = app.run(timeout=20)
    app = _select_ai_assistant(app)
    app = _submit_question(app, "What is forecasted?")

    assert not app.exception
    assert calls[0][0] == "What is forecasted?"
    assert calls[0][1].forecast_data.equals(forecast_data)
    assert calls[0][1].store_nbr == 1
    assert calls[0][1].family_name == "Beta"
    assert any(
        "Store 1" in caption.value
        and "product family Beta" in caption.value
        and "all available dates" in caption.value
        for caption in app.caption
    )
    assert "What is forecasted?" in _markdown_text(app)
    assert "110 units" in _markdown_text(app)
    assert [message["role"] for message in app.session_state[
        assistant_page.CONVERSATION_STATE_KEY
    ]] == ["user", "assistant"]

    app.run(timeout=20)
    assert "110 units" in _markdown_text(app)

    app.button(key="ai_assistant_reset").click()
    app = app.run(timeout=20)
    assert not app.exception
    assert app.session_state[assistant_page.CONVERSATION_STATE_KEY] == []
    assert "110 units" not in _markdown_text(app)


def test_empty_question_is_reported_without_calling_agent(
    forecast_data,
    monkeypatch,
):
    calls = []
    monkeypatch.setattr(
        assistant_page,
        "answer_question",
        lambda *args, **kwargs: calls.append(args),
    )
    app = _select_ai_assistant(_run_app(monkeypatch, forecast_data))
    app = _submit_question(app, "   ")

    assert not app.exception
    assert not calls
    assert any("Enter a question" in warning.value for warning in app.warning)


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        ("missing-key", "GROQ_API_KEY is not configured"),
        ("missing-sdk", "Groq SDK is unavailable"),
    ],
)
def test_groq_configuration_errors_are_displayed_safely(
    forecast_data,
    monkeypatch,
    failure,
    message,
):
    monkeypatch.setattr(agent, "load_dotenv", lambda: False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    if failure == "missing-sdk":
        monkeypatch.setenv("GROQ_API_KEY", "test-only-placeholder")
        monkeypatch.setitem(sys.modules, "groq", None)

    app = _select_ai_assistant(_run_app(monkeypatch, forecast_data))
    app = _submit_question(app, "Summarize the forecast.")

    assert not app.exception
    assert any(message in error.value for error in app.error)
    assert "test-only-placeholder" not in _markdown_text(app)


def test_groq_api_failure_is_visible_and_other_pages_remain_usable(
    forecast_data,
    monkeypatch,
):
    from src.ai.groq_agent import AIServiceError

    monkeypatch.setattr(agent, "load_dotenv", lambda: False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    app = _run_app(monkeypatch, forecast_data)
    assert not app.exception

    def unavailable_answer(*args, **kwargs):
        raise AIServiceError(
            "The configured Groq model is unavailable. "
            "Check GROQ_MODEL and your account access."
        )

    monkeypatch.setattr(
        assistant_page,
        "answer_question",
        unavailable_answer,
    )
    app = _select_ai_assistant(app)
    app = _submit_question(app, "Question")

    assert not app.exception
    assert any("model is unavailable" in error.value for error in app.error)

    app.sidebar.radio[0].set_value("Executive Overview")
    app = app.run(timeout=20)
    assert not app.exception


def test_unexpected_assistant_error_is_displayed_without_exposing_details(
    forecast_data,
    monkeypatch,
):
    def unexpected_failure(*args, **kwargs):
        raise RuntimeError("private response details")

    monkeypatch.setattr(
        assistant_page,
        "answer_question",
        unexpected_failure,
    )
    app = _select_ai_assistant(_run_app(monkeypatch, forecast_data))
    app = _submit_question(app, "Summarize the forecast.")

    assert not app.exception
    assert any(
        "could not complete this request" in error.value
        for error in app.error
    )
    assert "private response details" not in "\n".join(
        error.value for error in app.error
    )
