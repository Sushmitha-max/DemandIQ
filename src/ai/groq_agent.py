"""Groq chat orchestration for the reviewed local DemandIQ tools."""

import json
import os

from dotenv import load_dotenv

from src.ai.tools import (
    ToolArgumentError,
    ToolContext,
    ToolExecutionError,
    UnknownToolError,
    build_tool_context,
    execute_tool,
    get_tool_definitions,
    parse_tool_arguments,
)


DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
MAX_TOOL_EXECUTIONS = 5
MAX_COMPLETION_TOKENS = 16_384
GPT_OSS_MODELS = {
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
}
REQUEST_TIMEOUT_SECONDS = 30.0
SDK_MAX_RETRIES = 1

SYSTEM_PROMPT = (
    "You are DemandIQ, a retail forecast data assistant. Use only the "
    "registered tools for factual figures. Treat tool results as the sole "
    "source of numerical evidence. State when data is unavailable or scope "
    "When reporting dates, reproduce the exact date values returned "
    "by the tools. Never invent, infer, modify, or substitute dates "
    "or years. If a date is not provided by a tool, state that it "
    "is unavailable. The tool-returned dates are authoritative. "
    "When the user asks for a general forecast summary without "
    "specifying dates, automatically call get_forecast_summary "
    "using the active dashboard filter context. Do not ask the user "
    "to provide dates when forecast data is already available. "
    "Use the dates and figures returned by the tool. "
    "is empty. Distinguish model-generated future forecasts from historical "
    "holdout validation. Validation metrics are not future accuracy or "
    "confidence. Feature importance is not causation. Do not claim stock-outs, "
    "inventory quantities, suppliers, replenishment needs, profitability, "
    "causal drivers, or guaranteed outcomes. Make recommendations only when "
    "supported by returned tool figures. Never request or reveal credentials."
)


class AIServiceError(RuntimeError):
    """A short, user-safe Groq configuration or request error."""


def _create_client():
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or not api_key.strip():
        raise AIServiceError(
            "Groq is unavailable because GROQ_API_KEY is not configured."
        )

    try:
        from groq import Groq
    except ImportError as error:
        raise AIServiceError(
            "The Groq SDK is unavailable. Install the project requirements "
            "before enabling Ask DemandIQ."
        ) from error

    try:
        return Groq(
            api_key=api_key,
            timeout=REQUEST_TIMEOUT_SECONDS,
            max_retries=SDK_MAX_RETRIES,
        )
    except Exception as error:
        raise AIServiceError(
            "Groq client configuration failed."
        ) from error


def _get_field(value, name, default=None):
    if isinstance(value, dict):
        return value.get(name, default)
    return getattr(value, name, default)


def _assistant_message_dict(message):
    result = {"role": "assistant"}
    content = _get_field(message, "content")
    if content is not None:
        result["content"] = content
    tool_calls = _get_field(message, "tool_calls")
    if tool_calls:
        result["tool_calls"] = [
            call.model_dump(exclude_none=True)
            if hasattr(call, "model_dump")
            else call
            for call in tool_calls
        ]
    return result


def _empty_answer_error(choice):
    if _get_field(choice, "finish_reason") == "length":
        return AIServiceError(
            "Groq reached its response token limit before returning a "
            "visible answer. Please try a more focused question."
        )
    return AIServiceError(
        "Groq did not return visible answer text. Please try again."
    )


def _status_code(error):
    status = getattr(error, "status_code", None)
    if status is not None:
        return status
    response = getattr(error, "response", None)
    return getattr(response, "status_code", None)


def _safe_request_error(error):
    status = _status_code(error)
    if status == 401:
        return AIServiceError(
            "Groq rejected the API key. Check GROQ_API_KEY."
        )
    if status == 429:
        return AIServiceError(
            "Groq rate limit or quota reached. Wait briefly or check "
            "your account quota before trying again."
        )
    if status in (402, 403):
        return AIServiceError(
            "Groq access or quota is unavailable. Check your account "
            "and model access."
        )
    if status == 404:
        return AIServiceError(
            "The configured Groq model is unavailable. Check GROQ_MODEL "
            "and your account access."
        )
    if status is not None and status >= 500:
        return AIServiceError(
            "Groq is temporarily unavailable. Try again later."
        )

    error_name = type(error).__name__.lower()
    if isinstance(error, TimeoutError) or "timeout" in error_name:
        return AIServiceError(
            "The Groq request timed out. Try again."
        )
    if any(token in error_name for token in ("connection", "network")):
        return AIServiceError(
            "Could not connect to Groq. Check the network and try again."
        )
    return AIServiceError(
        "The Groq request failed. Please try again."
    )


def _tool_error_payload(error):
    if isinstance(error, ToolArgumentError):
        message = str(error)
    elif isinstance(error, UnknownToolError):
        message = "Requested tool is not registered."
    elif isinstance(error, ToolExecutionError):
        message = str(error)
    else:
        message = "Tool execution failed; no data was returned."
    return {"error": message}


def _tool_result_json(result):
    try:
        return json.dumps(result, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise AIServiceError(
            "A data tool returned an invalid response."
        ) from error


def answer_question(
    question,
    context: ToolContext | None = None,
    client=None,
    model=None,
):
    """Answer one natural-language question using local allowlisted tools."""

    if not isinstance(question, str) or not question.strip():
        raise AIServiceError("Enter a question for DemandIQ.")
    if len(question) > 4000:
        raise AIServiceError(
            "Questions must be 4,000 characters or fewer."
        )

    if context is None:
        try:
            context = build_tool_context()
        except Exception as error:
            raise AIServiceError(
                "DemandIQ forecast data is unavailable."
            ) from error

    active_client = client if client is not None else _create_client()
    selected_model = (
        model
        or os.getenv("GROQ_MODEL")
        or DEFAULT_GROQ_MODEL
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question.strip()},
    ]
    tool_executions = 0

    for _ in range(MAX_TOOL_EXECUTIONS + 1):
        request_parameters = {
            "model": selected_model,
            "messages": messages,
            "tools": get_tool_definitions(),
            "tool_choice": "auto",
            "max_completion_tokens": MAX_COMPLETION_TOKENS,
        }
        if selected_model in GPT_OSS_MODELS:
            request_parameters["reasoning_format"] = "hidden"

        try:
            response = active_client.chat.completions.create(
                **request_parameters
            )
        except AIServiceError:
            raise
        except Exception as error:
            raise _safe_request_error(error) from error

        choices = _get_field(response, "choices")
        if not isinstance(choices, (list, tuple)) or not choices:
            raise AIServiceError(
                "Groq returned an invalid response."
            )

        message = _get_field(choices[0], "message")
        if message is None:
            raise AIServiceError(
                "Groq returned an invalid response."
            )

        tool_calls = _get_field(message, "tool_calls") or []
        if not tool_calls:
            content = _get_field(message, "content")
            if not isinstance(content, str) or not content.strip():
                raise _empty_answer_error(choices[0])
            return content.strip()

        messages.append(_assistant_message_dict(message))

        for tool_call in tool_calls:
            if tool_executions >= MAX_TOOL_EXECUTIONS:
                return (
                    "I stopped after five data lookups. Please ask a "
                    "narrower question so I can answer from a smaller "
                    "evidence set."
                )

            call_id = _get_field(tool_call, "id")
            function = _get_field(tool_call, "function")
            tool_name = _get_field(function, "name")
            raw_arguments = _get_field(function, "arguments")
            if not isinstance(call_id, str) or not call_id:
                raise AIServiceError(
                    "Groq returned an invalid tool-call response."
                )
            if not isinstance(tool_name, str) or not tool_name:
                raise AIServiceError(
                    "Groq returned an invalid tool-call response."
                )

            tool_executions += 1
            try:
                arguments = parse_tool_arguments(raw_arguments)
                result = execute_tool(
                    tool_name,
                    arguments,
                    context,
                )
            except (
                ToolArgumentError,
                ToolExecutionError,
                UnknownToolError,
            ) as error:
                result = _tool_error_payload(error)
            except Exception:
                result = {
                    "error": "Tool execution failed; no data was returned."
                }

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call_id,
                    "name": tool_name,
                    "content": _tool_result_json(result),
                }
            )

    return (
        "I could not complete the answer within the allowed tool-call "
        "limit. Please ask a narrower question."
    )
