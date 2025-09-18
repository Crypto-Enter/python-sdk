"""
CryptoEnter Tron Indexer Python SDK

Lightweight client for interacting with the Tron Indexer API as described in api-docs.yml.

Usage:
    from cryptoenter_sdk import TronIndexerClient

    client = TronIndexerClient(api_key="your-key")
    health = client.health()
    print(health)

The SDK uses only the Python standard library (urllib) and does not require external dependencies.
"""

from .client import TronIndexerClient
from .errors import ApiError, NotFoundError, ValidationError, UnauthorizedError

__all__ = [
    "TronIndexerClient",
    "ApiError",
    "NotFoundError",
    "ValidationError",
    "UnauthorizedError",
]

__version__ = "0.1.0"
