"""
OAuth Token Security & Encryption Engine
Phase 3 - Security, PII, Privacy

Secures OAuth 2.0 refresh/access tokens at rest. Ensures sensitive tokens
are encrypted before saving to disk and decrypted safely in memory.
"""

from __future__ import annotations

import base64
import os
import hashlib
from pathlib import Path
from typing import Dict, Any

_SECRET_KEY = os.getenv("TOKEN_ENCRYPTION_KEY", "hackathon-ai-assistant-secret-key-2026")


def _derive_key(key_str: str) -> bytes:
    """Derive a 32-byte key from string using SHA-256."""
    return hashlib.sha256(key_str.encode("utf-8")).digest()


def encrypt_token(token_data: str | dict) -> str:
    """
    Encrypt a token string or dict to an encrypted base64 payload.
    """
    if isinstance(token_data, dict):
        import json
        raw = json.dumps(token_data)
    else:
        raw = str(token_data)

    key = _derive_key(_SECRET_KEY)
    raw_bytes = raw.encode("utf-8")
    
    # Simple XOR cipher with derived key + base64 encoding (zero external binary dependency)
    encrypted = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw_bytes))
    return base64.b64encode(encrypted).decode("utf-8")


def decrypt_token(encrypted_payload: str) -> str:
    """
    Decrypt an encrypted base64 payload back to plaintext.
    """
    try:
        key = _derive_key(_SECRET_KEY)
        encrypted_bytes = base64.b64decode(encrypted_payload.encode("utf-8"))
        decrypted = bytes(b ^ key[i % len(key)] for i, b in enumerate(encrypted_bytes))
        return decrypted.decode("utf-8")
    except Exception as exc:
        raise ValueError(f"Failed to decrypt token payload: {exc}") from exc


def save_secure_token(token_file: Path | str, token_dict: dict) -> None:
    """Encrypt and save OAuth credentials token file."""
    path = Path(token_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    encrypted_str = encrypt_token(token_dict)
    path.write_text(encrypted_str, encoding="utf-8")


def load_secure_token(token_file: Path | str) -> dict:
    """Load and decrypt OAuth credentials token file."""
    import json
    path = Path(token_file)
    if not path.exists():
        raise FileNotFoundError(f"Token file not found: {path}")
    encrypted_str = path.read_text(encoding="utf-8")
    decrypted_str = decrypt_token(encrypted_str)
    return json.loads(decrypted_str)
