"""Relay TV volume presses to the receiver."""

import asyncio
import logging

from aiohttp import ClientError

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .bravia import Bravia, BraviaError
from .const import (
    BASELINE,
    BLOCKED_SOURCES,
    CONF_CAP,
    CONF_HOST,
    CONF_PSK,
    CONF_RECEIVER,
    ERROR_INTERVAL,
    IDLE_INTERVAL,
    INTERVAL,
    MAX_STEPS,
    RECEIVER_SCALE,
)
from .logic import notches

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    tv = Bravia(
        async_get_clientsession(hass), entry.data[CONF_HOST], entry.data[CONF_PSK]
    )
    entry.async_create_background_task(
        hass, _relay(hass, tv, entry.data), "theater_volume_relay"
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return True  # the background task is cancelled with the entry


async def _relay(hass: HomeAssistant, tv: Bravia, config) -> None:
    receiver = config[CONF_RECEIVER]
    cap = config[CONF_CAP]
    armed = False  # the first reading after idle or an error is only reset
    failing = False
    while True:
        state = hass.states.get(receiver)
        if (
            state is None
            or state.state != "on"
            or state.attributes.get("source") in BLOCKED_SOURCES
        ):
            armed = False
            await asyncio.sleep(IDLE_INTERVAL)
            continue
        try:
            volume = await tv.speaker_volume()
            if volume is not None and volume != BASELINE:
                steps = notches(volume, BASELINE, MAX_STEPS) if armed else 0
                await tv.set_speaker_volume(BASELINE)
                await _step(hass, receiver, steps, cap)
            armed = True
            failing = False
            await asyncio.sleep(INTERVAL)
        except (BraviaError, ClientError, TimeoutError) as err:
            if not failing:
                _LOGGER.warning("TV volume relay paused: %s", err)
                failing = True
            armed = False
            await asyncio.sleep(ERROR_INTERVAL)
        except Exception:  # keep the loop alive; a dead loop is a silent failure
            _LOGGER.exception("TV volume relay error")
            armed = False
            await asyncio.sleep(ERROR_INTERVAL)


async def _step(hass: HomeAssistant, receiver: str, steps: int, cap: float) -> None:
    for _ in range(abs(steps)):
        level = hass.states.get(receiver).attributes.get("volume_level") or 0
        if steps > 0 and level * RECEIVER_SCALE >= cap:
            return
        await hass.services.async_call(
            "media_player",
            "volume_up" if steps > 0 else "volume_down",
            {"entity_id": receiver},
            blocking=True,
        )
