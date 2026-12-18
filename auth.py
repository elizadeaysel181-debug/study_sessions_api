import os
import secrets
from typing import Optional

from fastapi import Header, HTTPException, status

API_TOKEN = os.getenv("API_TOKEN", "secret-token-123")


def verify_token(
    x_token: Optional[str] = Header(default=None, alias="X-Token"),
) -> str:
    if not x_token or not secrets.compare_digest(
        x_token.encode("utf-8"),
        API_TOKEN.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Token header",
        )
    return x_token