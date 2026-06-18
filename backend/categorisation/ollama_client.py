"""Thin transport layer for the local Ollama HTTP API.

This module never catches errors itself — connection failures, timeouts,
and non-2xx responses all propagate as exceptions. categoriser.py is
responsible for catching them and applying the "Other" + needs_review
fallback, since that's the only place with enough context to do so safely.
"""

import os

import requests

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
REQUEST_TIMEOUT_SECONDS = 30


def call_ollama(prompt: str) -> str:
    """Send a prompt to the local Ollama instance and return the raw
    response text (expected to be a JSON string, since callers request
    `format: "json"`).
    """
    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["response"]
