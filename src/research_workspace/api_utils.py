"""Utilities for OpenAI API calls used in benchmark curation."""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any

from openai import OpenAI


def build_openai_client() -> OpenAI:
    """Create an OpenAI client from the local workspace environment."""
    return OpenAI(api_key=os.environ["OPENAI_API_KEY"])


def parse_json_object(text: str) -> dict[str, Any]:
    """Extract the first JSON object from a model response."""
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in response: {text[:500]}")
    return json.loads(match.group(0))


def call_json_response(
    client: OpenAI,
    model: str,
    prompt: str,
    max_attempts: int = 4,
    sleep_seconds: float = 1.5,
) -> dict[str, Any]:
    """Call the Responses API and parse a JSON object from the reply."""
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = client.responses.create(
                model=model,
                input=prompt,
            )
            return parse_json_object(response.output_text)
        except Exception as exc:  # pragma: no cover - network/retry path
            last_error = exc
            if attempt == max_attempts:
                raise
            time.sleep(sleep_seconds * attempt)
    assert last_error is not None
    raise last_error
