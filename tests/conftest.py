"""Shared fixtures."""
from __future__ import annotations

import time

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.plantaelight.const import API_BASE, DOMAIN

DEVICE_ID = "dev-1"

DEVICES = [
    {
        "id": DEVICE_ID,
        "name": "Grow panel",
        "productType": "Panel",
        "capabilities": ["onoff", "brightness", "channels", "recipe"],
        "channels": [{"position": 1, "colorId": 7, "name": "Deep Blue"}],
        "recipes": [{"id": "r1", "name": "Basil"}],
    }
]

STATE = {
    "reachable": True,
    "power": "on",
    "brightnessPct": 50,
    "channels": [{"position": 1, "value": 40}],
    "recipe": None,
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components/ in every test."""
    yield


def make_token(**extra) -> dict:
    return {
        "access_token": "access",
        "id_token": "id",
        "refresh_token": "refresh",
        "token_type": "Bearer",
        "expires_in": 3600,
        "expires_at": time.time() + 3600,
        **extra,
    }


@pytest.fixture
def config_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="PlantaeLight",
        unique_id=DOMAIN,
        data={"auth_implementation": DOMAIN, "token": make_token()},
    )


@pytest.fixture
def mock_api(aioclient_mock):
    """Healthy backend for setup / polling."""
    aioclient_mock.get(f"{API_BASE}/integrations/v1/meta", json={"minPollSeconds": 30})
    aioclient_mock.get(f"{API_BASE}/integrations/v1/devices", json=DEVICES)
    aioclient_mock.get(
        f"{API_BASE}/integrations/v1/devices/{DEVICE_ID}/state", json=STATE
    )
    return aioclient_mock
