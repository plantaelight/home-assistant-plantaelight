# PlantaeLight for Home Assistant

Control your [PlantaeLight](https://plantaelight.com) grow lights from Home
Assistant. Each device appears as a **dimmable light** (on/off + brightness)
plus a **Brightness** slider, a **Recipe** selector and one **0–100 % slider per colour channel** (for example Deep Blue, Hyper
Red, Far Red, White, named like in the PlantaeLight app).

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
| Reachability (`available`) | ✅ real (device presence) |
| On/off + brightness **reads** | ✅ from last command (`DeviceCommands`) |
| On/off + brightness **actuation** | ✅ publishes the `/lighting` payload |
| Recipe (`select`): pick one to start it (stage 1, lights' day starts now in HA's time zone, replaces the running one); "No recipe" stops it | ✅ |
| Colour channels (one `number` slider each) | ✅ read + set; the other channels and brightness stay as they are |

Brightness is the master `BB` byte of the light payload; off is an all-zero
payload. See the backend `docs/integrations/README.md` §1a for the control
path.

## Requirements

- Home Assistant 2024.12 or newer (the PlantaeLight logo shows from 2026.3).
- A PlantaeLight **Pro** subscription (or Admin/Operator of a PlantaeLight
  Business workspace).
- The **My Home Assistant** integration (part of the default configuration).
  The first sign-in asks my.home-assistant.io for your Home Assistant
  address once.

<!-- ha-marketplace:exclude-start -->
## Installation

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=plantaelight&repository=home-assistant-plantaelight&category=integration)

1. Click the badge (Home Assistant 2026.11+: Marketplace; older versions:
   HACS → ⋮ → **Custom repositories** → add this repository as an
   **Integration**).
2. Install **PlantaeLight**.
<!-- ha-marketplace:exclude-end -->

## Setup

[![Open your Home Assistant instance and start setting up PlantaeLight.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=plantaelight)

1. **Settings → Devices & services → Add integration → PlantaeLight.**
2. Sign in with your PlantaeLight account and allow access.
3. Each of your lights appears as a dimmable light.

There is no client ID or secret to enter: the integration ships its own
public (PKCE) OAuth client.

## How it works

- Cloud polling: Home Assistant talks to the PlantaeLight cloud, which
  relays to your light, so an internet connection is needed.
- State is refreshed every 30 seconds (the server can ask for longer), so
  changes made in the PlantaeLight app show up in Home Assistant within
  about 30 seconds.
- Commands from Home Assistant show in the app's Activity like app
  commands.
- A light is **unavailable** when it is offline, or when your account no
  longer has access (Pro ended, or the integration is switched off).

## Notes for maintainers

- **Public client + PKCE.** The `home-assistant` Cognito app client
  (`9tgjkeasegekq45eb5cl6ao3f`, app user pool `eu-central-1_tHuaGDa2H`) has no
  secret, so the token exchange uses PKCE
  (`oauth.PlantaeLightPkceImplementation`). It is registered with
  `config_entry_oauth2_flow.async_register_implementation` in the config flow's
  `async_step_user` (HA has not run `async_setup` yet when the first flow
  starts) and again in `async_setup_entry`. No `application_credentials`
  dependency, so users never see that dialog.
- **Brand images** ship in `custom_components/plantaelight/brand/`
  (`icon.png` 256 px, `icon@2x.png` 512 px); HA 2026.x serves them locally
  before falling back to brands.home-assistant.io.
  - **Authorize:** `https://login.plantaelight.com/oauth2/authorize` (Cognito
    custom domain, managed login v2, same branding style as the AI connector)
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
- **First live sign-in.** The PKCE/no-secret token exchange is wired to the
  HA 2026.12 helpers and Cognito accepts the authorize request; confirm on
  the first real sign-in that `id_token` is in the token response.

## License

MIT, see [LICENSE](LICENSE).
