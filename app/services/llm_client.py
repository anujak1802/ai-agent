# app/services/llm_client.py
import os
import time
import openai

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
openai.api_key = OPENAI_API_KEY

async def call_chat_completion(prompt, model="gpt-4o-mini", **kwargs):
    """
    Simple wrapper for OpenAI chat completion using the sync client in an async wrapper.
    For production prefer the official async client or run blocking calls in threadpool.
    """
    # If using openai.ChatCompletion.acreate (async) in your installed version, prefer that.
    start = time.time()
    # If sync API only, use run_in_executor (here example is pseudo-async)
    resp = openai.ChatCompletion.create(
        model=model,
        messages=[{"role":"user","content":prompt}],
        **kwargs
    )
    end = time.time()
    duration_ms = int((end - start) * 1000)

    # token accounting: API returns usage for many clients in resp['usage']
    usage = resp.get("usage", {})
    tokens_prompt = usage.get("prompt_tokens", 0)
    tokens_completion = usage.get("completion_tokens", 0)
    # cost calc: you can map costs per token by model; store mapping config elsewhere
    return {
        "raw": resp,
        "duration_ms": duration_ms,
        "tokens_prompt": tokens_prompt,
        "tokens_completion": tokens_completion,
    }
