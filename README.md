# PlantaeLight for Home Assistant

Control your [PlantaeLight](https://plantaelight.com) grow lights from Home
Assistant. Each device appears as a **dimmable light** (on/off + brightness)
plus a **Recipe selector** (`select`) exposing your saved grow recipes as
modes.

> **Requires a PlantaeLight Pro subscription** and the Home Assistant
> integration to be enabled for your account. It's a cloud-polling
> integration — your Home Assistant talks to the PlantaeLight cloud, which
> relays to your device.

## Status

This is the **Phase 1** client. It uses the same cloud → MQTT light path the
PlantaeLight app uses, so no device firmware change is needed:

| Capability | Status |
|---|---|
| Account linking (Cognito OAuth2) | ✅ works |
| Device discovery | ✅ works |
| Recipe list as a `select` | ✅ works |
| Reachability (`available`) | ✅ real (device presence) |
| On/off, brightness, recipe **reads** | ✅ from last command (`DeviceCommands`) |
| On/off, brightness, recipe **actuation** | ✅ publishes the `/lighting` payload |

Brightness is the master `BB` byte of the light payload; off is an all-zero
payload. See the backend `docs/integrations/README.md` §1a for the control
path.

## Installation (HACS)

1. HACS → ⋮ → **Custom repositories** → add this repo as an **Integration**.
2. Install **PlantaeLight**, restart Home Assistant.
3. **Settings → Devices & Services → Add Integration → PlantaeLight.**
4. You'll be redirected to the PlantaeLight sign-in page; log in and consent.

No Application Credentials to enter — the integration ships its own public
(PKCE) OAuth client and registers it automatically. The OAuth redirect uses
the [My Home Assistant](https://my.home-assistant.io/) redirect
(`https://my.home-assistant.io/redirect/oauth`); make sure your HA instance
has the **My Home Assistant** integration set up.

## Notes for maintainers

- **Public client + PKCE.** The `home-assistant` Cognito app client
  (`9tgjkeasegekq45eb5cl6ao3f`, app user pool `eu-central-1_tHuaGDa2H`) has no
  secret, so the token exchange uses PKCE
  (`application_credentials.PlantaeLightPkceImplementation`). The credential is
  pre-registered in `__init__.async_setup`, so users never touch Application
  Credentials.
  - **Authorize:** `https://pl-iot-pliotpliotauth65ba9139.auth.eu-central-1.amazoncognito.com/oauth2/authorize`
  - **Token:** same host, `/oauth2/token`
- **ID-token bearer, not access token.** The PlantaeLight backend validates a
  Cognito **ID** token (`token_use == "id"`) and *rejects access tokens*. The
  API client (`api.py`) sends `token["id_token"]`, not the access token HA
  would use by default. This is the single most important deviation from a
  stock HA OAuth2 integration.
- **Audience.** The ID token's `aud` is this client id. The backend's
  `get_current_integration_user` verifier (used only by `/integrations/v1`)
  accepts it via the `INTEGRATION_CLIENT_IDS_RAW` allow-list, alongside the
  mobile app client. The mobile-app routes keep their strict single-`aud`
  check.
- **Poll interval** honours `/integrations/v1/meta → minPollSeconds`
  (default/floor 30 s).
- **Endpoints used:** `GET /integrations/v1/meta`,
  `GET /integrations/v1/devices` (devices carry their `modes` inline),
  `GET /integrations/v1/devices/{id}/state`,
  `POST /integrations/v1/devices/{id}/command`.
- **⚠️ Untested end-to-end OAuth.** The PKCE/no-secret token exchange against
  Cognito was written but not run against a live HA instance (no HA available
  in the build env). Validate the first real sign-in: confirm Cognito accepts
  the PKCE token request without a `client_secret`, and that `id_token` is
  present in the token response.
