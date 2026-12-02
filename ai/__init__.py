"""The AI that words the coach's comments: Gemini by default, any provider with a key.

    client, why_off = ai.connect()          # reads the key from .env
    client.chat(system, user)               # -> one string

providers.py is the list of providers (add a row to add one). client.py is the one client.
"""

from .client import AiConfig, AiError, ChatClient, clean, connect, load_env, resolve
from .providers import PROVIDERS, Provider

__all__ = ["PROVIDERS", "AiConfig", "AiError", "ChatClient", "Provider", "clean", "connect", "load_env", "resolve"]
