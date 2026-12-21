"""Streamlit chat page for the local DemandIQ Groq assistant."""

import logging

import streamlit as st

from src.ai.groq_agent import AIServiceError, answer_question
from src.ai.tools import ToolArgumentError, build_tool_context
from src.ui.components import show_page_header


logger = logging.getLogger(__name__)
CONVERSATION_STATE_KEY = "ai_assistant_conversation"
QUESTION_STATE_KEY = "ai_assistant_question"


def _date_value(value):
    if value is None:
        return None
    return value.date() if hasattr(value, "date") else value


def _filter_scope_caption(
    forecast_data,
    start_date,
    end_date,
    store_nbr,
    family_name,
):
    if forecast_data.empty:
        scope_description = "the active forecast scope is empty"
    else:
        available_start = forecast_data["sales_date"].min().date()
        available_end = forecast_data["sales_date"].max().date()
        active_start = _date_value(start_date) or available_start
        active_end = _date_value(end_date) or available_end
        full_date_range = (
            active_start == available_start
            and active_end == available_end
        )

        if (
            full_date_range
            and store_nbr is None
            and family_name is None
        ):
            scope_description = (
                "no narrowing dashboard filters are active, so "
                "forecast-data tools use all available data"
            )
        else:
            scope_parts = [
                (
                    "all available dates"
                    if full_date_range
                    else (
                        f"dates {active_start:%Y-%m-%d} "
                        f"to {active_end:%Y-%m-%d}"
                    )
                )
            ]
            if store_nbr is not None:
                scope_parts.append(f"Store {store_nbr}")
            if family_name is not None:
                scope_parts.append(f"product family {family_name}")
            scope_description = (
                "forecast scope ("
                + ", ".join(scope_parts)
                + ")"
            )

    return (
        f"Answers use {scope_description}. Store rankings ignore a selected "
        "store, and product-family rankings ignore a selected family. "
        "Validation metrics and feature importance are global model "
        "information, not filter-scoped."
    )


def _show_message(message):
    with st.chat_message(message["role"]):
        if message.get("is_error"):
            st.error(message["content"])
        else:
            st.markdown(message["content"])


def render_ai_assistant(
    forecast_data,
    start_date,
    end_date,
    store_nbr=None,
    family_name=None,
):
    """Render a chat interface scoped to the dashboard's active filters."""

    st.session_state.setdefault(CONVERSATION_STATE_KEY, [])

    show_page_header(
        "AI Assistant",
        "Ask natural-language questions about forecast and model data.",
    )
    st.caption(
        "Answers use DemandIQ's allowlisted, read-only data tools. "
        + _filter_scope_caption(
            forecast_data,
            start_date,
            end_date,
            store_nbr,
            family_name,
        )
        + " Forecasts are estimates, not observed future sales."
    )

    if st.button("Reset conversation", key="ai_assistant_reset"):
        st.session_state[CONVERSATION_STATE_KEY] = []
        st.session_state[QUESTION_STATE_KEY] = ""

    for message in st.session_state[CONVERSATION_STATE_KEY]:
        _show_message(message)

    with st.form("ai_assistant_form", clear_on_submit=True):
        question = st.text_input(
            "Your question",
            key=QUESTION_STATE_KEY,
            placeholder="Ask about forecast sales, stores, families, or validation",
        )
        submitted = st.form_submit_button(
            "Send",
            key="ai_assistant_send",
            use_container_width=True,
        )

    if not submitted:
        return

    if not question or not question.strip():
        st.warning("Enter a question before sending.")
        return

    conversation = st.session_state[CONVERSATION_STATE_KEY]
    conversation.append({"role": "user", "content": question.strip()})

    try:
        context = build_tool_context(
            forecast_data=forecast_data,
            start_date=start_date,
            end_date=end_date,
            store_nbr=store_nbr,
            family_name=family_name,
        )
        with st.spinner("DemandIQ is preparing an evidence-based answer..."):
            answer = answer_question(question.strip(), context=context)
    except (AIServiceError, ToolArgumentError) as error:
        conversation.append(
            {
                "role": "assistant",
                "content": str(error),
                "is_error": True,
            }
        )
    except Exception:
        logger.error(
            "Unexpected error while processing an AI Assistant question."
        )
        conversation.append(
            {
                "role": "assistant",
                "content": (
                    "DemandIQ could not complete this request. Please try "
                    "again; if the issue persists, contact the project "
                    "maintainer."
                ),
                "is_error": True,
            }
        )
    else:
        conversation.append({"role": "assistant", "content": answer})

    st.rerun()
