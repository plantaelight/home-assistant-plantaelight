"""Constants for the PlantaeLight integration."""

DOMAIN = "plantaelight"

# ── PlantaeLight cloud API ──────────────────────────────────────────────
# Public smart-home device API (admin gateway). All integration endpoints
# live under /integrations/v1/* and require a Cognito **ID token** bearer
# (see API_TOKEN_KIND below).
API_BASE = "https://hxtav65o4i.execute-api.eu-central-1.amazonaws.com"

# IMPORTANT: the PlantaeLight backend validates a Cognito **ID** token
# (token_use == "id", audience == the app-client id) and explicitly
# REJECTS access tokens. Home Assistant's OAuth2 session yields an
# access token by default, so the API client must send token["id_token"]
# as the bearer instead. See api.py.
API_TOKEN_KIND = "id_token"

# ── Cognito Hosted UI (OAuth2 auth-code + PKCE) ─────────────────────────
# The dedicated "home-assistant" PUBLIC app client in the PlantaeLight app
# user pool (eu-central-1_tHuaGDa2H). Public client = no secret → PKCE. The
# component pre-registers this credential (see __init__.async_setup) so the
# user never has to paste a client id/secret.
OAUTH2_CLIENT_ID = "9tgjkeasegekq45eb5cl6ao3f"
# Branded Cognito custom domain (managed login, same style as the AI connector).
OAUTH2_DOMAIN = "login.plantaelight.com"
OAUTH2_AUTHORIZE = f"https://{OAUTH2_DOMAIN}/oauth2/authorize"
OAUTH2_TOKEN = f"https://{OAUTH2_DOMAIN}/oauth2/token"
# `openid` is required for Cognito to return an id_token (the token the
# PlantaeLight backend validates); the rest carry the user profile.
OAUTH2_SCOPES = ["openid", "email", "profile"]

# ── Polling ─────────────────────────────────────────────────────────────
# The backend advertises a minimum poll interval at /integrations/v1/meta
# (minPollSeconds). We never poll faster than that.
DEFAULT_POLL_INTERVAL = 30
MIN_POLL_INTERVAL = 30

# ── Capability keys (mirror device_control._capabilities()) ─────────────
CAP_ONOFF = "onoff"
CAP_BRIGHTNESS = "brightness"
CAP_RECIPE = "recipe"
# Per-colour-channel control: the device lists `channels` [{position, colorId,
# name, key}] and its state carries `channels` [{position, value 0-100}].
CAP_CHANNELS = "channels"

MANUFACTURER = "PlantaeLight"
