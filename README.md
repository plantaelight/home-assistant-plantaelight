# PlantaeLight for Home Assistant

Control your [PlantaeLight](https://plantaelight.com) grow lights from Home
Assistant. Each device appears as a **dimmable light** (on/off + brightness)
plus a **Brightness** slider, a **Recipe** selector and one **0–100 % slider per colour channel** (for example Deep Blue, Hyper
Red, Far Red, White, named like in the PlantaeLight app).

> **Requires a PlantaeLight Pro subscription** and the Home Assistant
> integration to be enabled for your account. It's a cloud-polling
> integration — your Home Assistant talks to the PlantaeLight cloud, which
> relays to your device.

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

## License

MIT, see [LICENSE](LICENSE).
