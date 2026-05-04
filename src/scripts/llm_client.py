import asyncio
import json
import os
import time
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

from src.scripts.formater import BASE_DIR, get_promtp

load_dotenv(BASE_DIR / ".env")

client = OpenAI(
    api_key=os.getenv("API_KEY")
)  # requires OPENAI_API_KEY in env or explicit api_key

_MAX_RETRIES = 6
_BACKOFF_BASE = 2.0  # seconds; doubles each attempt: 2, 4, 8, 16, 32, 64


def _parse_json(raw_text: str) -> Dict[str, Any]:
    text = raw_text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and start < end:
        text = text[start : end + 1]
    return json.loads(text)


def _call_api(prompt: str, model: str, max_output_tokens: int) -> Dict[str, Any]:
    for attempt in range(_MAX_RETRIES):
        try:
            completion = client.responses.create(
                model=model,
                input=prompt,
                max_output_tokens=max_output_tokens,
            )
            raw_text = completion.output[0].content[0].text
            return _parse_json(raw_text)
        except RateLimitError:
            if attempt == _MAX_RETRIES - 1:
                raise
            wait = _BACKOFF_BASE * (2**attempt)
            time.sleep(wait)


def call_llm(
    prompt_index: int = 1,
    model: str = "gpt-4.1-mini",
    max_output_tokens: int = 256,
    **kwargs: str,
) -> Dict[str, Any]:
    """
    Build the full prompt with get_promtp, send it to the LLM, and return the parsed JSON.
    Accepts CSV field kwargs (question, option_a, option_b, option_c, option_d, domain, approach, etc.).
    """
    prompt = get_promtp(prompt_index=prompt_index, **kwargs)
    return _call_api(prompt, model, max_output_tokens)


async def call_llm_async(
    sem: asyncio.Semaphore,
    prompt_index: int = 1,
    model: str = "gpt-4.1-mini",
    max_output_tokens: int = 256,
    **kwargs: str,
) -> Dict[str, Any]:
    """
    Async, non-blocking version of call_llm.
    Uses asyncio.to_thread so the synchronous OpenAI SDK call does not block the event loop.
    A shared Semaphore limits concurrency to avoid rate-limit errors.
    """
    prompt = get_promtp(prompt_index=prompt_index, **kwargs)
    async with sem:
        return await asyncio.to_thread(_call_api, prompt, model, max_output_tokens)
