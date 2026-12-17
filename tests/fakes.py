"""A fake AI model for tests, so no test calls the real API."""

from edumind.models import LLMResponse


class FakeLLM:
    """Returns scripted replies in order (repeating the last one) and records every call."""

    def __init__(self, responses: str | list[str]) -> None:
        self.responses = [responses] if isinstance(responses, str) else list(responses)
        self.calls: list[dict] = []

    def __call__(
        self,
        system: str,
        messages: list[dict],
        max_tokens: int | None = None,
        model: str | None = None,
        think: bool = True,
    ) -> LLMResponse:
        """Record the call and return the next scripted reply."""
        self.calls.append(
            {"system": system, "messages": messages, "max_tokens": max_tokens, "model": model, "think": think}
        )
        index = min(len(self.calls) - 1, len(self.responses) - 1)
        return LLMResponse(
            text=self.responses[index], input_tokens=100, output_tokens=50, model="fake"
        )
