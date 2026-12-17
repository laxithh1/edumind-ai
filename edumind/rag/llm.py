"""The one place EduMind talks to the AI model (DeepSeek). Everything that needs AI calls ask_llm()."""

import sys
from functools import lru_cache

import anthropic

from edumind import config
from edumind.errors import EduMindError, log_info
from edumind.models import LLMResponse

@lru_cache(maxsize=1)
def _get_client() -> anthropic.Anthropic:
    """Create the client once, pointed at DeepSeek's Anthropic-compatible endpoint."""
    return anthropic.Anthropic(api_key=config.get_api_key(), base_url=config.LLM_BASE_URL)


def ask_llm(
    system: str,
    messages: list[dict],
    max_tokens: int | None = None,
    model: str | None = None,
    think: bool = True,
) -> LLMResponse:
    """Send one request to DeepSeek and return its text and token counts.

    think=False turns the model's thinking off: faster, and all of max_tokens goes to the answer.
    """
    model = model or config.llm_model()
    max_tokens = max_tokens or config.LLM_MAX_TOKENS
    if think:
        options = {"output_config": {"effort": config.LLM_EFFORT}}
    else:
        options = {"thinking": {"type": "disabled"}}
    client = _get_client()
    try:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
            **options,
        )
    except (anthropic.AuthenticationError, anthropic.PermissionDeniedError) as exc:
        raise EduMindError(
            "The DeepSeek API key is missing or invalid. Check your .env file.", "llm"
        ) from exc
    except anthropic.RateLimitError as exc:
        raise EduMindError(
            "DeepSeek is busy right now (rate limit). Wait a minute and try again.", "llm"
        ) from exc
    except anthropic.APIConnectionError as exc:  # also covers timeouts
        raise EduMindError("Can't reach DeepSeek. Check your internet connection.", "llm") from exc
    except anthropic.APIStatusError as exc:
        raise EduMindError(
            f"DeepSeek returned an error (status {exc.status_code}). Try again.", "llm"
        ) from exc

    if response.stop_reason == "refusal":
        raise EduMindError("The AI declined to answer this request. Try rephrasing it.", "llm")

    text = "".join(block.text for block in response.content if block.type == "text").strip()
    if not text:
        raise EduMindError("The AI returned an empty answer. Try again.", "llm")
    if response.stop_reason == "max_tokens":
        log_info("llm", f"model={model} stopped at the {max_tokens}-token limit; the answer may be cut off")

    # DeepSeek leaves cached tokens out of input_tokens, so add them back for the true total.
    cached_tokens = getattr(response.usage, "cache_read_input_tokens", None) or 0
    input_tokens = response.usage.input_tokens + cached_tokens
    output_tokens = response.usage.output_tokens
    log_info("llm", f"model={model} in={input_tokens} out={output_tokens}")
    return LLMResponse(text, input_tokens, output_tokens, model)


if __name__ == "__main__":
    prompt = sys.argv[1] if len(sys.argv) > 1 else "Reply with exactly the word OK."
    try:
        reply = ask_llm("You are a helpful assistant.", [{"role": "user", "content": prompt}])
    except EduMindError:
        sys.exit(1)  # the error line was already printed
    print(reply.text)
    print(f"model: {reply.model}")
    print(f"tokens: in={reply.input_tokens} out={reply.output_tokens}")
