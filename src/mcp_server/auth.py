"""Simple Bearer-token authentication for the HTTP MCP transport."""

from __future__ import annotations

import os

from mcp.server.auth.provider import AccessToken, TokenVerifier


class StaticTokenVerifier(TokenVerifier):
    """Verify one token from MCP_AUTH_TOKEN (use JWT/introspection in production)."""

    async def verify_token(self, token: str) -> AccessToken | None:
        expected = os.getenv("MCP_AUTH_TOKEN", "")
        if not expected or token != expected:
            return None
        return AccessToken(token=token, client_id="research-paper-client", scopes=["papers:read"])

