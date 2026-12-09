# AI Playground – Understanding LLM Parameters

A beginner-friendly chatbot built with Python, Streamlit, and the OpenAI Python SDK. It sends chat requests to OpenRouter and lets you explore how temperature, output token limits, and streaming affect responses.

## Prerequisites

- macOS
- Python 3.11 or newer
- An OpenRouter account and API key
- VS Code with the Python extension (recommended)

Check your Python version in the VS Code terminal:

```zsh
python3 --version
```

## Installation

From the VS Code terminal, go to this project folder:

```zsh
cd "AI-Chatbot-Project"
```

Create a virtual environment in the project folder:

```zsh
python3 -m venv .venv
```

Activate it on macOS using the default zsh or bash terminal:

```zsh
source .venv/bin/activate
```

When it is active, your terminal prompt normally starts with `(.venv)`. Install the packages:

```zsh
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

In VS Code, press **Cmd+Shift+P**, choose **Python: Select Interpreter**, and select the Python interpreter inside this project's `.venv` folder.

## Configure the OpenRouter API key

The project includes a `.env` file with empty values. Open it in VS Code and add your key:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=
```

Do not share or commit your API key. The `.env` file is listed in `.gitignore`. You can also copy `.env.example` to `.env` if needed.

`.env.example` is a blank template only; the app does not load it. Never put your real API key in that file. For a deployed app, add the key in Streamlit Community Cloud under **App settings → Secrets** instead of relying on your local `.env`.

`OPENROUTER_MODEL` is optional. When it is blank, the app selects the first model returned by OpenRouter's current model list. To choose a default, copy a model ID shown in the app into this setting. On startup, the app checks that the configured model is currently available and uses an available model if it is not.

## Run the application

With the virtual environment activated, run:

```zsh
streamlit run app.py
```

Streamlit opens the app in your browser. Use the sidebar to adjust the LLM settings, edit the system prompt, and enter a question. Your chat history stays available for the current browser session; use **Clear Chat** to remove it.

## Deploy on Streamlit Community Cloud

Community Cloud deploys apps from GitHub. The project folder should be the repository root so the app file is `app.py` and its dependencies are in `requirements.txt`.

1. Create a GitHub repository for this project and publish the files in this folder. Do not upload `.env`; `.gitignore` excludes it.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and choose **Create app**.
3. Select your repository and branch, and set the app file path to `app.py`.
4. In the deployment's **Advanced settings** or app **Settings → Secrets**, add your OpenRouter settings in TOML format:

   ```toml
   OPENROUTER_API_KEY = "your_openrouter_api_key_here"
   OPENROUTER_MODEL = ""
   ```

   Add your real key directly in Streamlit's Secrets settings, not in GitHub or this README. Streamlit makes root-level secrets available as environment variables, which the app reads.
5. Deploy the app and open the URL Streamlit provides.

The app's API key is not shown in the interface, but visitors who can use a public app can send requests that consume credits from your OpenRouter account. Only share the deployed app if you are comfortable with that usage.

## Understanding the parameters

### Temperature

Temperature controls how varied a response can be. Lower values tend to produce more predictable answers, while higher values can produce more creative or varied answers. The app allows values from `0` to `2`, with a default of `0.7`.

### Maximum Output Tokens

This setting limits how much text the model can generate in one response. Tokens are pieces of words and punctuation, not necessarily complete words. A lower limit can make a response shorter; a response may stop when it reaches the limit.

### Streaming

When streaming is enabled, the response appears progressively as the model generates it. When disabled, the app waits and displays the complete response after generation finishes.
