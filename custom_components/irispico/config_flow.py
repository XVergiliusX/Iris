"""Configuration flow for Iris."""

import re
from typing import Any
from unicodedata import category

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_NAME


from .const import CONF_DISPLAY_ID, DOMAIN

_SCHEMA = vol.Schema({
    vol.Required(CONF_DISPLAY_ID): str,
    vol.Required(CONF_NAME): str,
})


class IrisPicoConfigFlow(ConfigFlow, domain=DOMAIN):
    """Configure one virtual display."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Validate and create a display."""
        errors: dict[str, str] = {}
        if user_input is not None:
            display_id = user_input[CONF_DISPLAY_ID]
            name = user_input[CONF_NAME]
            if not re.fullmatch(r"[a-z][a-z0-9_-]{0,127}", display_id):
                errors[CONF_DISPLAY_ID] = "invalid_display_id"
            if (
                not 1 <= len(name) <= 100
                or name != name.strip()
                or any(category(char) == "Cc" for char in name)
            ):
                errors[CONF_NAME] = "invalid_name"
            if not errors:
                await self.async_set_unique_id(display_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=name, data=user_input)

        return self.async_show_form(
            step_id="user", data_schema=_SCHEMA, errors=errors
        )
