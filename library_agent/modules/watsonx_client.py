"""
IBM Watsonx.ai integration — wraps IBM Granite (and compatible) models.

Supports both IBM Cloud SaaS endpoints  (*.ml.cloud.ibm.com)
and Cloud Pak for Data / on-premise endpoints (*.dai.cloud.ibm.com or custom).

IBM Cloud SaaS  → authenticate with api_key only.
CP4D / on-prem  → authenticate with api_key + version (set IBM_CPD_VERSION in .env,
                   default "5.0"; must match your installed software version).

Active model (free AU-SYD plan): ibm/granite-8b-code-instruct
  — supports text_chat + text_generation functions.
"""
import os
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference


_client: ModelInference | None = None

_REQUIRED_VARS = ["IBM_API_KEY", "IBM_PROJECT_ID", "IBM_URL"]

# SaaS hostnames use the ml.cloud.ibm.com pattern.
# Anything else is treated as a CP4D / on-prem deployment.
_SAAS_HOST_SUFFIX = "ml.cloud.ibm.com"


def _validate_env() -> None:
    """Raise a clear error if any required env var is missing."""
    missing = [v for v in _REQUIRED_VARS if not os.environ.get(v)]
    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Make sure your .env file exists in the library_agent/ directory "
            "and contains IBM_API_KEY, IBM_PROJECT_ID, and IBM_URL. "
            "Copy .env.example → .env and fill in your IBM Cloud credentials."
        )


def _is_saas(url: str) -> bool:
    """Return True when the URL points to IBM Cloud SaaS (ml.cloud.ibm.com)."""
    return _SAAS_HOST_SUFFIX in url


def _build_credentials(url: str, api_key: str) -> Credentials:
    """
    Build the correct Credentials object for the endpoint type.

    SaaS  → Credentials(url, api_key)
    CP4D  → Credentials(url, api_key, version=...)
    """
    if _is_saas(url):
        return Credentials(url=url, api_key=api_key)

    # Cloud Pak for Data requires a 'version' field.
    # Set IBM_CPD_VERSION in your .env to match your CP4D installation.
    cpd_version = os.environ.get("IBM_CPD_VERSION", "5.0")
    return Credentials(url=url, api_key=api_key, version=cpd_version)


def _get_client() -> ModelInference:
    global _client
    if _client is None:
        _validate_env()
        url = os.environ["IBM_URL"]
        credentials = _build_credentials(url, os.environ["IBM_API_KEY"])
        # Params are passed per-call in chat(), not at init, so the model
        # client is created cleanly without default generation params.
        _client = ModelInference(
            model_id=os.environ.get("MODEL_ID", "ibm/granite-8b-code-instruct"),
            credentials=credentials,
            project_id=os.environ["IBM_PROJECT_ID"],
        )
    return _client


def _chat_params() -> dict:
    """Build generation parameters from env vars for each chat call."""
    return {
        "max_tokens": int(os.environ.get("MAX_TOKENS", 1024)),
        "temperature": float(os.environ.get("TEMPERATURE", 0.7)),
        "top_p": float(os.environ.get("TOP_P", 0.9)),
    }


def chat(messages: list[dict], system_prompt: str) -> str:
    """
    Send a chat request to IBM Granite via Watsonx.ai.

    Args:
        messages: list of {"role": "user"|"assistant", "content": str}
        system_prompt: the assembled system instructions

    Returns:
        The model's reply as a plain string.
    """
    client = _get_client()

    # Build the full messages list with system prompt first
    full_messages = [{"role": "system", "content": system_prompt}] + messages

    response = client.chat(
        messages=full_messages,
        params=_chat_params(),
    )
    return response["choices"][0]["message"]["content"].strip()
