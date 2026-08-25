"""Structured LLM adapter. In development without a key, conservative local extraction is used.
The fallback never invents evidence and keeps the demo runnable offline."""
import json
from typing import Callable, Type
from pydantic import BaseModel, ValidationError
from app.config import settings


class LlmValidationError(ValueError):
    pass


class LlmServiceError(RuntimeError):
    pass


def structured_response(prompt: str, schema: Type[BaseModel], fallback: Callable[[], dict]):
    if not settings.openai_api_key:
        return schema.model_validate(fallback())
    from openai import OpenAI
    client = OpenAI(api_key=settings.openai_api_key, timeout=30.0, max_retries=1)
    last_error = None
    for attempt in range(2):
        try:
            extra = "\nYour previous response failed validation. Return only valid JSON matching the schema." if attempt else ""
            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=[{"role": "system", "content": "Return only JSON. Do not invent evidence."}, {"role": "user", "content": prompt + extra}],
                response_format={"type": "json_object"},
                temperature=0,
            )
            return schema.model_validate(json.loads(response.choices[0].message.content))
        except (ValidationError, json.JSONDecodeError, TypeError, KeyError) as exc:
            last_error = exc
        except Exception as exc:
            # Provider/network failures are not treated as malformed output and are surfaced safely.
            raise LlmServiceError("The language-model service is unavailable. Please try again.") from exc
    raise LlmValidationError("LLM response failed strict schema validation after one retry.") from last_error
