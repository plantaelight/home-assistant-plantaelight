"""Thin async client for the PlantaeLight integrations API.

Wraps the /integrations/v1/* endpoints. Authentication is delegated to
Home Assistant's OAuth2 session, but with one PlantaeLight-specific twist:
the backend requires a Cognito **ID token** (it rejects access tokens), so
we pull ``id_token`` out of the stored token rather than using the access
token HA would hand us by default.
"""
from __future__ import annotations

from typing import Any
from urllib.parse import quote

from aiohttp import ClientResponseError, ClientSession
from homeassistant.helpers import config_entry_oauth2_flow

from .const import API_BASE


class PlantaeLightAuthError(Exception):
    """Raised when the backend rejects our token (401/403)."""


class PlantaeLightApiError(Exception):
    """Raised on any other non-2xx response."""


class PlantaeLightApiClient:
    """Async wrapper around /integrations/v1/*."""

    def __init__(
        self,
        websession: ClientSession,
        oauth_session: config_entry_oauth2_flow.OAuth2Session,
    ) -> None:
        self._web = websession
        self._oauth = oauth_session

    async def _bearer(self) -> str:
        # Ensure the token is fresh (refreshes via Cognito if needed), then
        # return the ID token — NOT the access token (see const.API_TOKEN_KIND).
        await self._oauth.async_ensure_token_valid()
        token = self._oauth.token
        return token.get("id_token") or token["access_token"]

    async def _request(self, method: str, path: str, **kw: Any) -> Any:
        headers = {"Authorization": f"Bearer {await self._bearer()}"}
        try:
            async with self._web.request(
                method, f"{API_BASE}{path}", headers=headers, **kw
            ) as resp:
                if resp.status in (401, 403):
                    raise PlantaeLightAuthError(f"{resp.status} on {path}")
                resp.raise_for_status()
                if resp.status == 204:
                    return None
                return await resp.json()
        except ClientResponseError as err:
            raise PlantaeLightApiError(str(err)) from err

    # ── reads ──
    async def async_get_meta(self) -> dict:
        return await self._request("GET", "/integrations/v1/meta")

    async def async_get_devices(self) -> list[dict]:
        """Each device carries its mode list inline (see integrations_devices)."""
        return await self._request("GET", "/integrations/v1/devices")

    async def async_get_state(self, device_id: str) -> dict:
        return await self._request(
            "GET", f"/integrations/v1/devices/{quote(str(device_id), safe='')}/state"
        )

    # ── writes ──
    async def async_command(
        self,
        device_id: str,
        *,
        power: str | None = None,
        brightness_pct: int | None = None,
        mode_id: str | None = None,
        channels: dict[int, int] | None = None,
        recipe: dict | None = None,
    ) -> dict:
        body: dict[str, Any] = {}
        if power is not None:
            body["power"] = power
        if brightness_pct is not None:
            body["brightnessPct"] = brightness_pct
        if mode_id is not None:
            body["modeId"] = mode_id
        if recipe is not None:
            # {"id": <recipeId> | None (stop), "timeZone": <IANA>}
            body["recipe"] = recipe
        if channels:
            body["channels"] = [
                {"position": int(p), "value": int(v)} for p, v in channels.items()
            ]
        return await self._request(
            "POST", f"/integrations/v1/devices/{quote(str(device_id), safe='')}/command", json=body
        )
