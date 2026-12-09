"""A small Streamlit playground for exploring LLM response parameters."""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful, knowledgeable, and professional AI assistant. "
    "Provide clear, accurate, and structured answers."
)


@st.cache_data(ttl=3600, show_spinner=False)
def get_available_models(api_key: str) -> list[str]:
    """Fetch model IDs from OpenRouter so the app does not assume availability."""
    client = OpenAI(api_key=api_key, base_url=OPENROUTER_BASE_URL)
    models = client.models.list()
    return sorted({model.id for model in models})


def api_error_message(error: Exception) -> str:
    """Turn common OpenRouter errors into messages that are useful to users."""
    if isinstance(error, AuthenticationError):
        return (
            "The OpenRouter API key was rejected. Check OPENROUTER_API_KEY in your "
            "local .env file or Streamlit Cloud Secrets."
        )
    if isinstance(error, RateLimitError):
        return "OpenRouter rate limit reached. Wait a little and try again."
    if isinstance(error, APIConnectionError):
        return "Could not connect to OpenRouter. Check your internet connection and try again."
    if isinstance(error, APIStatusError):
        if error.status_code == 402:
            return "Your OpenRouter account has insufficient credits. Add credits, then try again."
        if error.status_code == 404:
            return "The selected model is no longer available. Choose another model from the list."
        if error.status_code == 403:
            return "OpenRouter denied this request. Check your account access and API key permissions."
        if error.status_code == 400:
            return (
                "OpenRouter rejected the request. The model may not support these settings; "
                "try another available model."
            )
        return f"OpenRouter returned an error (HTTP {error.status_code}). Please try again."
    return "An unexpected OpenRouter error occurred. Please try again."


def get_setting(name: str) -> str:
    """Read configuration from environment variables or Streamlit secrets."""
    value = os.getenv(name, "").strip()
    if value:
        return value

    try:
        return str(st.secrets.get(name, "")).strip()
    except FileNotFoundError:
        return ""


def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))
    st.set_page_config(page_title="AI Playground", page_icon="💬", layout="wide")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if st.session_state.pop("clear_user_prompt", False):
        st.session_state.user_prompt = ""

    api_key = get_setting("OPENROUTER_API_KEY")
    configured_model = get_setting("OPENROUTER_MODEL")
    client = OpenAI(api_key=api_key, base_url=OPENROUTER_BASE_URL) if api_key else None
    available_models: list[str] = []
    model_error: Exception | None = None

    with st.sidebar:
        st.header("LLM Configuration")
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=2.0,
            value=0.7,
            step=0.1,
            help=(
                "Temperature controls the randomness and creativity of AI responses. "
                "Lower values produce more predictable responses, while higher values "
                "produce more varied responses."
            ),
        )
        max_tokens = st.number_input(
            "Maximum Output Tokens",
            min_value=50,
            max_value=4000,
            value=500,
            step=50,
            help=(
                "Maximum output tokens control the maximum amount of text the AI can "
                "generate in its response. Tokens are pieces of words, not necessarily "
                "complete words."
            ),
        )
        stream_response = st.toggle(
            "Stream Response",
            value=True,
            help=(
                "Streaming displays the AI response progressively as it is generated "
                "instead of waiting for the entire response."
            ),
        )

        if api_key:
            try:
                available_models = get_available_models(api_key)
            except (AuthenticationError, RateLimitError, APIConnectionError, APIStatusError) as error:
                model_error = error

        if available_models:
            default_index = (
                available_models.index(configured_model)
                if configured_model in available_models
                else 0
            )
            selected_model = st.selectbox(
                "Model",
                options=available_models,
                index=default_index,
                help="Models are loaded from OpenRouter and only listed when currently available.",
            )
            if configured_model and configured_model not in available_models:
                st.warning(
                    "OPENROUTER_MODEL is not in the current available-model list. "
                    "The first available model is selected instead."
                )
        else:
            selected_model = ""
            st.selectbox(
                "Model",
                options=["Unavailable until models load"],
                disabled=True,
                help="Add a valid API key and connect to OpenRouter to load available models.",
            )

        if not api_key:
            st.warning(
                "Add OPENROUTER_API_KEY to your local .env file or Streamlit Cloud "
                "Secrets to load models and chat."
            )
        elif model_error is not None:
            st.error(api_error_message(model_error))
        elif not available_models:
            st.error("OpenRouter returned no available models. Check your account and try again.")

    st.title("AI Playground")
    st.caption("Explore how LLM settings change the way an AI responds.")
    st.caption("Built by Ved Bhat")
    st.subheader("System Prompt")
    system_prompt = st.text_area(
        "Set the assistant's behavior",
        value=DEFAULT_SYSTEM_PROMPT,
        height=110,
        help="This instruction guides the assistant's responses for your requests.",
        label_visibility="collapsed",
        key="system_prompt",
    )

    history_col, clear_col = st.columns([5, 1])
    with history_col:
        st.subheader("Chat History")
    with clear_col:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    for exchange in st.session_state.chat_history:
        with st.chat_message("user"):
            st.markdown(exchange["user"])
        with st.chat_message("assistant"):
            st.markdown(exchange["assistant"])

    with st.form("chat_form"):
        user_prompt = st.text_area(
            "Your Prompt",
            placeholder="Ask me anything...",
            height=120,
            key="user_prompt",
        )
        submitted = st.form_submit_button("Generate Response", type="primary")

    if submitted:
        if not user_prompt.strip():
            st.error("Please enter a prompt before generating a response.")
            return
        if not api_key or client is None:
            st.error(
                "Missing API key. Add OPENROUTER_API_KEY to your local .env file "
                "or Streamlit Cloud Secrets."
            )
            return
        if model_error is not None:
            st.error(api_error_message(model_error))
            return
        if not selected_model:
            st.error("No available model was loaded. Check your API key and connection.")
            return

        with st.chat_message("user"):
            st.markdown(user_prompt)

        answer = ""
        try:
            with st.spinner("Generating response..."):
                if stream_response:
                    response_stream = client.chat.completions.create(
                        model=selected_model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=temperature,
                        max_tokens=int(max_tokens),
                        stream=True,
                    )
                    with st.chat_message("assistant"):
                        response_placeholder = st.empty()
                        response_parts: list[str] = []
                        for chunk in response_stream:
                            if chunk.choices:
                                content = chunk.choices[0].delta.content
                                if isinstance(content, str):
                                    response_parts.append(content)
                                    response_placeholder.markdown(
                                        "".join(response_parts) + "▌"
                                    )
                        answer = "".join(response_parts)
                        response_placeholder.markdown(answer or "_The model returned an empty response._")
                else:
                    completion = client.chat.completions.create(
                        model=selected_model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=temperature,
                        max_tokens=int(max_tokens),
                        stream=False,
                    )
                    answer = completion.choices[0].message.content or ""
                    with st.chat_message("assistant"):
                        st.markdown(answer or "_The model returned an empty response._")
        except (AuthenticationError, RateLimitError, APIConnectionError, APIStatusError) as error:
            st.error(api_error_message(error))
            return

        st.session_state.chat_history.append(
            {"user": user_prompt, "assistant": answer}
        )
        st.session_state.clear_user_prompt = True
        st.rerun()


if __name__ == "__main__":
    main()
