"""The one place the engine talks to Claude.

Every stage calls `EngineLLM.structured()` with a Pydantic model; the API's
structured-output mode means the response either parses into it or fails
here with a clear, user-facing error. Mock mode returns canned outputs so
the whole pipeline (and the test suite) runs without an API key.
"""

from __future__ import annotations

from typing import Optional, Type, TypeVar

from pydantic import BaseModel, ValidationError

from .config import Settings

T = TypeVar("T", bound=BaseModel)

# Models where thinking is always on and a server-side refusal fallback is
# available: if a stage is ever declined, the API re-runs it on the
# next-best model inside the same call instead of failing the audit.
_FALLBACK_MODELS = ("claude-fable", "claude-mythos", "claude-opus-5")
_FALLBACK_BETA = "server-side-fallback-2026-07-01"


class EngineError(RuntimeError):
    """A stage could not produce its output. Message is user-facing."""


class EngineLLM:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = None

    @property
    def client(self):
        if self._client is None:
            import anthropic

            self._client = anthropic.Anthropic()
        return self._client

    def structured(
        self,
        *,
        stage: str,
        system: str,
        prompt: str,
        output_model: Type[T],
        effort: Optional[str] = None,
    ) -> T:
        if self.settings.mock:
            from . import mocks

            return mocks.build(stage, output_model)

        import anthropic

        kwargs = dict(
            model=self.settings.model,
            max_tokens=self.settings.max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
            output_format=output_model,
        )
        if effort:
            kwargs["output_config"] = {"effort": effort}

        use_fallbacks = self.settings.fallbacks and self.settings.model.startswith(
            _FALLBACK_MODELS
        )
        try:
            if use_fallbacks:
                response = self.client.beta.messages.parse(
                    betas=[_FALLBACK_BETA], fallbacks="default", **kwargs
                )
            else:
                response = self.client.messages.parse(**kwargs)
        except anthropic.AuthenticationError as e:
            raise EngineError(
                "Claude API key missing or invalid. Set ANTHROPIC_API_KEY "
                "(see .env.example), or run with --mock to try the pipeline "
                "without API calls."
            ) from e
        except anthropic.RateLimitError as e:
            raise EngineError(
                f"Rate limited by the Claude API during the '{stage}' stage. "
                "Wait a minute and re-run — finished stages are cheap to redo."
            ) from e
        except anthropic.APIStatusError as e:
            raise EngineError(
                f"Claude API error during the '{stage}' stage "
                f"(HTTP {e.status_code}): {e.message}"
            ) from e
        except anthropic.APIConnectionError as e:
            raise EngineError(
                f"Could not reach the Claude API during the '{stage}' stage. "
                "Check your network and retry."
            ) from e
        except TypeError as e:
            # The SDK raises a bare TypeError (not AuthenticationError) when
            # no credentials resolve at all — the most common first-run state.
            if "Could not resolve authentication method" in str(e):
                raise EngineError(
                    "No Claude API key found. Set ANTHROPIC_API_KEY "
                    "(see .env.example), or run with --mock to try the "
                    "pipeline without API calls."
                ) from e
            raise
        except ValidationError as e:
            raise EngineError(
                f"The '{stage}' stage returned output that didn't fit its "
                "schema — this can happen when a response is cut short or "
                "declined mid-stream. Re-run the command; finished stages "
                "are cheap to redo."
            ) from e

        if response.stop_reason == "refusal":
            detail = ""
            if response.stop_details and response.stop_details.explanation:
                detail = f" ({response.stop_details.explanation})"
            raise EngineError(
                f"The model declined the '{stage}' stage{detail}. "
                "Check the intake for anything that reads as a real person's "
                "private data and re-run."
            )
        if response.parsed_output is None:
            raise EngineError(
                f"The '{stage}' stage returned no structured output "
                f"(stop_reason={response.stop_reason}). Re-run the command."
            )
        return response.parsed_output
