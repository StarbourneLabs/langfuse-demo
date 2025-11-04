"""Langfuse setup and initialization utilities."""

import os
import uuid

from langfuse.callback import CallbackHandler


def initialize_langfuse(secret_key: str, public_key: str, host: str) -> CallbackHandler:
    """Initialize Langfuse callback handler with explicit credentials.

    Args:
        secret_key: Langfuse secret key.
        public_key: Langfuse public key.
        host: Langfuse host URL.

    Returns:
        CallbackHandler configured with the provided credentials.

    Raises:
        ValueError: If any of the required credentials are missing.
    """
    if not secret_key or not public_key or not host:
        raise ValueError("Missing Langfuse credentials. Please check your .env file.")

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "")
    base_url = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")

    # Initialize callback handler with explicit credentials
    callback_handler = CallbackHandler(
        secret_key=secret_key,
        public_key=public_key,
        host=base_url,
        session_id=str(uuid.uuid4()),
    )

    print("✓ Langfuse handler initialized successfully")

    return callback_handler


def print_trace_url(trace_id: str, base_url: str = "https://cloud.langfuse.com"):
    """Print a clickable URL to view the trace in Langfuse UI.

    Args:
        trace_id: The trace ID to view.
        base_url: The Langfuse base URL (default: EU cloud).
    """
    # Extract project ID from the base URL if it's a full trace URL,
    # otherwise construct the URL pattern
    print(f"\n🔍 View trace in Langfuse:")
    print(f"   Trace ID: {trace_id}")
    print(f"   URL: {base_url}/traces/{trace_id}\n")
