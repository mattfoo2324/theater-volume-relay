"""Ask for the TV address, key and receiver."""

from aiohttp import ClientError
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import selector

from .bravia import Bravia, BraviaAuthError
from .const import CONF_CAP, CONF_HOST, CONF_PSK, CONF_RECEIVER, DEFAULT_CAP, DOMAIN


class RelayConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            tv = Bravia(
                async_get_clientsession(self.hass),
                user_input[CONF_HOST],
                user_input[CONF_PSK],
            )
            try:
                await tv.check_key()
            except BraviaAuthError:
                errors["base"] = "invalid_auth"
            except (ClientError, TimeoutError, ValueError):
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(user_input[CONF_HOST])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="Theater Volume Relay", data=user_input
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PSK): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required(CONF_RECEIVER): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="media_player")
                ),
                vol.Required(CONF_CAP, default=DEFAULT_CAP): vol.Coerce(float),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
